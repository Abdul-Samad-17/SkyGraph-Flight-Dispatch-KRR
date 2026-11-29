"""SkyGraph local dashboard: real RDF routing, queries, link proposals and evidence.

Run: python src/dashboard.py --port 8765
Only loopback clients are accepted. API credentials never reach the browser.
"""
import argparse
import json
import mimetypes
import secrets
import threading
import time
import webbrowser
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from data_access import ROOT, fingerprint, rows, polygons
from routing import DispatchKG, F, TRUE, py
from copilot import Copilot
from grounded_qa import KnowledgeQA, BENCHMARK, QUESTIONS, run_comparison
from sparql_verify import execute
from embeddings import load_model, suggest_links
import llm

WEB = ROOT / "Dashboard"


def read_json(path, default=None):
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


class DashboardService:
    def __init__(self):
        self.kg = DispatchKG()
        self.cp = Copilot(self.kg)
        self.qa = KnowledgeQA()
        self.lock = threading.RLock()
        self.token = secrets.token_urlsafe(32)
        self.job = None
        self.model = self.meta = None
        self.model_error = None
        try:
            self.model, self.meta = load_model(ROOT / "Results/models/transe.npz")
        except (OSError, ValueError) as error:
            self.model_error = str(error)
        self.started = datetime.now(timezone.utc).isoformat()

    def snapshot(self):
        kg, g = self.kg, self.kg.g
        airports = []
        for code, uri in sorted(kg.airports.items()):
            airports.append(dict(code=code, uri=uri, icao=py(g.value(uri, F("icaoCode"))), name=kg.name(uri),
                                 lat=py(g.value(uri, F("latitude"))), lon=py(g.value(uri, F("longitude"))),
                                 runway=py(g.value(uri, F("longestRunwayM"))), operational=TRUE in g.objects(uri, F("isOperational")),
                                 hub=F("HubAirport") in g.types(uri), country=kg.name(g.value(uri, F("locatedIn")))))
        aircraft = [dict(id=key, name=kg.name(uri), range=py(g.value(uri, F("rangeKm"))),
                         runway=py(g.value(uri, F("minRunwayM"))), speed=py(g.value(uri, F("cruiseSpeedKmh"))))
                    for key, uri in sorted(kg.aircraft.items())]
        segments = []
        for segment in kg.segments:
            a, b = kg.seg_endpoints(segment)
            segments.append(dict(id=segment, origin=kg.code(a), destination=kg.code(b), km=kg.seg_dist(segment),
                                 blocked=bool(g.objects(segment, F("blockedBy"))),
                                 causes=[kg.name(c) for c in sorted(g.objects(segment, F("blockedBy")))],
                                 feasible=[key for key, ac in sorted(kg.aircraft.items()) if g.has(segment, F("isFeasibleFor"), ac)]))
        geo = polygons()
        areas = [dict(uri=uri, name=kg.name(uri), polygon=geo[uri], active=TRUE in g.objects(uri, F("isActive")),
                      kind="zone" if uri in kg.zones else "hazard", severity=py(g.value(uri, F("severity"))),
                      blocks=(F("RestrictedZone") in g.types(uri) or
                              (F("WeatherHazard") in g.types(uri) and py(g.value(uri, F("severity"))) >= 3)))
                 for uri in sorted(kg.zones + kg.hazards)]
        return dict(airports=airports, aircraft=aircraft, segments=segments, areas=areas,
                    explicit_triples=len(kg.reasoner.explicit), inferred_triples=len(kg.reasoner.inferred_triples()),
                    dataset_sha256=fingerprint(), server_started=self.started, csrf_token=self.token,
                    llm_configured=llm.available(), llm_configuration=llm.configuration(), model_available=self.model is not None, model_error=self.model_error,
                    cqs=[dict(id=cq, query=qid, question=QUESTIONS[cq]) for cq, qid in BENCHMARK],
                    queries=[dict(id=p.name[:3], name=p.stem[4:].replace("_", " ")) for p in sorted((ROOT / "SPARQL_Queries").glob("*.rq"))])

    def route(self, body):
        origin, dest, aircraft = (body.get(k, "") for k in ("origin", "destination", "aircraft"))
        if origin not in self.kg.airports or dest not in self.kg.airports or aircraft not in self.kg.aircraft:
            raise ValueError("Choose known origin, destination and aircraft")
        avoid = body.get("avoid", [])
        if not isinstance(avoid, list) or not all(isinstance(a, str) and a in self.kg.zones + self.kg.hazards for a in avoid):
            raise ValueError("Unknown avoidance constraint")
        with self.lock:
            result = self.kg.route(self.kg.airports[origin], self.kg.airports[dest], self.kg.aircraft[aircraft], frozenset(avoid))
        return result

    def question(self, body):
        cq = body.get("cq", "")
        if not isinstance(cq, str) or len(cq) > 2000:
            raise ValueError("Invalid question")
        if body.get("live") and not llm.available():
            raise ValueError(llm.setup_hint())
        with self.lock:
            return self.qa.answer(cq, use_llm=bool(body.get("live", False)))

    def query(self, body):
        query_id = body.get("id")
        if query_id not in [f"q{i:02d}" for i in range(1, 17)]:
            raise ValueError("Choose a catalog query q01 to q16")
        path = next((ROOT / "SPARQL_Queries").glob(query_id + "_*.rq"))
        query = path.read_text(encoding="utf-8")
        with self.lock:
            columns, result = execute(self.qa.graph, query)
        return dict(id=query_id, columns=columns, rows=result, sparql=query, source="Executed RDFLib SPARQL 1.1")

    def links(self, body):
        if self.model is None:
            raise ValueError(self.model_error or "Train embeddings first")
        if self.meta["dataset_sha256"] != fingerprint():
            raise ValueError("Dataset changed; retrain and restart the dashboard")
        k = body.get("k", 5)
        if not isinstance(k, int) or not 1 <= k <= 20:
            raise ValueError("Candidate count must be 1 to 20")
        with self.lock:
            result = suggest_links(self.kg, self.model, {e: i for i, e in enumerate(self.meta["entities"])},
                                   self.meta["airports"], self.meta["train"], str(body.get("origin", "")),
                                   str(body.get("aircraft", "")), k)
        if "error" in result:
            raise ValueError(result["error"])
        return result

    def entity(self, code):
        if code not in self.kg.airports:
            raise ValueError("Unknown airport")
        uri, g = self.kg.airports[code], self.kg.g
        facts = []
        for triple in sorted(g.triples(uri, None, None), key=str):
            if triple[1] == F("networkReachable"):
                continue
            derivation = self.kg.reasoner.deriv.get(triple)
            facts.append(dict(subject=uri, predicate=self.kg.reasoner.short(triple[1]),
                              value=py(triple[2]), kind="inferred" if derivation else "explicit",
                              rule=derivation[0] if derivation else None))
        return dict(code=code, uri=uri, facts=facts)

    def evaluations(self):
        comparisons = []
        for path in sorted((ROOT / "Results/llm_comparison").glob("*/comparison.json"), reverse=True):
            try:
                data = read_json(path)
                comparisons.append(dict(run=path.parent.name, complete=data.get("experiment_complete", False),
                                        live=data.get("requested_live", False), summary=data.get("summary", {}),
                                        pairs=len(data.get("rows", [])), provider=data.get("provider", "anthropic"), model=data.get("model"), paused=data.get("paused", False)))
            except (OSError, ValueError):
                continue
        return dict(embeddings=read_json(ROOT / "Results/phase2_embedding_results.json", {}),
                    verification=read_json(ROOT / "Results/verification_summary.json", {}),
                    sparql=read_json(ROOT / "Results/sparql/verification.json", {}),
                    dispatcher=read_json(ROOT / "Results/phase3_evaluation.json", {}),
                    source_audit=read_json(ROOT / "Results/source_audit.json", {}), comparisons=comparisons,
                    llm_configured=llm.available(), llm_configuration=llm.configuration(), job=self.job)

    def start_comparison(self):
        if not llm.available():
            raise ValueError(llm.setup_hint())
        with self.lock:
            if self.job and self.job["status"] == "running":
                raise ValueError("A comparison is already running")
            run = datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S%fZ")
            output = ROOT / "Results/llm_comparison" / run
            self.job = dict(run=run, status="running", started=datetime.now(timezone.utc).isoformat())
        def work():
            try:
                result = run_comparison(live=True, output=output, verbose=False)
                self.job.update(status="complete" if result["experiment_complete"] else "finished_with_errors")
            except Exception as error:
                self.job.update(status="failed", error=type(error).__name__)
        threading.Thread(target=work, daemon=True).start()
        return dict(self.job)

    def readiness(self):
        evidence = []
        names = ("01_dashboard_operations", "02_dashboard_knowledge", "03_dashboard_hybrid", "04_dashboard_evaluation",
                 "05_graphdb_repository", "06_graphdb_import", "07_graphdb_query_q09", "08_graphdb_inference",
                 "09_graphdb_visual_graph", "10_protege_hierarchy", "11_protege_properties", "12_protege_reasoner",
                 "13_anthropic_comparison")
        for name in names:
            present = [str(p.relative_to(ROOT)) for ext in ("png", "jpg", "jpeg")
                       for p in (ROOT / "Evidence").glob(name + "." + ext) if p.stat().st_size > 0]
            evidence.append(dict(id=name, files=present, present=bool(present), verification="file presence only; contents require review"))
        return dict(evidence=evidence, llm_configured=llm.available(),
                    guide="COMPLETION_GUIDE.md", dataset_sha256=fingerprint())


class Handler(BaseHTTPRequestHandler):
    server_version = "SkyGraph/2"

    @property
    def service(self):
        return self.server.service

    def log_message(self, format, *args):
        # Never log request bodies or API credentials.
        pass

    def send(self, status, body, content_type="application/json; charset=utf-8"):
        raw = json.dumps(body, default=str, ensure_ascii=False).encode() if content_type.startswith("application/json") else body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(raw)

    def valid_host(self):
        return self.headers.get("Host", "").split(":")[0] in ("localhost", "127.0.0.1")

    def do_GET(self):
        if not self.valid_host():
            return self.send(403, {"error": "Loopback Host required"})
        path, _, query = self.path.partition("?")
        try:
            if path == "/api/snapshot":
                return self.send(200, self.service.snapshot())
            if path == "/api/evaluation":
                return self.send(200, self.service.evaluations())
            if path == "/api/readiness":
                return self.send(200, self.service.readiness())
            if path == "/api/entity":
                return self.send(200, self.service.entity(urllib.parse.parse_qs(query).get("code", [""])[0]))
            if path == "/api/health":
                return self.send(200, dict(status="ok", llm_configured=llm.available()))
            if path == "/download":
                relative = urllib.parse.parse_qs(query).get("path", [""])[0]
                target = (ROOT / relative).resolve()
                allowed = ("Report", "Results", "Visualization", "Dataset", "Ontology", "SPARQL_Queries", "Evidence")
                if not target.is_relative_to(ROOT) or not target.relative_to(ROOT).parts or target.relative_to(ROOT).parts[0] not in allowed + ("COMPLETION_GUIDE.md", "DEMO_AND_VIVA.md", "README.md"):
                    return self.send(403, {"error": "File is outside the evidence export folders"})
            else:
                relative = urllib.parse.unquote(path).lstrip("/") or "index.html"
                target = (WEB / relative).resolve()
                if not target.is_relative_to(WEB):
                    return self.send(403, {"error": "Invalid asset path"})
            if not target.is_file():
                return self.send(404, {"error": "File not found"})
            return self.send(200, target.read_bytes(), mimetypes.guess_type(target.name)[0] or "application/octet-stream")
        except (ValueError, KeyError, TypeError) as error:
            return self.send(400, {"error": str(error)})
        except OSError:
            return self.send(500, {"error": "Cannot read the requested artifact"})

    def do_POST(self):
        origin = self.headers.get("Origin")
        allowed_origins = (f"http://127.0.0.1:{self.server.server_port}", f"http://localhost:{self.server.server_port}")
        if not self.valid_host() or (origin and origin not in allowed_origins) or not secrets.compare_digest(self.headers.get("X-SkyGraph-Token", ""), self.service.token):
            # Drain a bounded rejected body before closing (avoids TCP resets on Windows).
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if 0 < length <= 32768:
                    self.rfile.read(length)
            except ValueError:
                pass
            return self.send(403, {"error": "Reload the local dashboard before making requests"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 32768:
                raise ValueError("Request body must be 1 to 32768 bytes")
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError("Expected a JSON object")
            methods = {"/api/route": self.service.route, "/api/question": self.service.question,
                       "/api/query": self.service.query, "/api/links": self.service.links}
            if self.path == "/api/compare":
                return self.send(202, self.service.start_comparison())
            if self.path not in methods:
                return self.send(404, {"error": "Unknown API action"})
            return self.send(200, methods[self.path](body))
        except (ValueError, KeyError, TypeError) as error:
            return self.send(400, {"error": str(error)})
        except Exception:
            return self.send(500, {"error": "The calculation failed; check the dataset and rebuild artifacts"})


def create_server(port=8765):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.service = DashboardService()
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true", help="Open the dashboard in your default browser")
    args = parser.parse_args()
    server = create_server(args.port)
    print(f"SkyGraph dashboard: http://127.0.0.1:{server.server_port}", flush=True)
    print("Local academic snapshot. Press Ctrl+C to stop. Restart after changing data or model configuration.", flush=True)
    if args.open:
        webbrowser.open(f"http://127.0.0.1:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
