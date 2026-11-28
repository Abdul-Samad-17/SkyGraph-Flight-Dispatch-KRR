"""Load an empty existing GraphDB repository, or verify all 16 real queries.

Create the repository in Workbench first. This helper never creates/deletes a
repository or clears existing data. Requires GraphDB to be running separately.
"""
import argparse
import csv
import json
import urllib.parse
from collections import Counter
from pathlib import Path
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen
from data_access import ROOT, fingerprint
from reasoner import load_graphs, Reasoner
from expected_results import compute_all
from sparql_verify import normal


def request(url, data, content_type, accept="application/sparql-results+json"):
    req = Request(url, data=data, headers={"Content-Type": content_type, "Accept": accept})
    with urlopen(req, timeout=45) as response:
        return response.read()


def query(endpoint, sparql):
    raw = request(endpoint, urllib.parse.urlencode({"query": sparql}).encode(), "application/x-www-form-urlencoded")
    data = json.loads(raw)
    if "boolean" in data:
        return ["ask"], [(str(data["boolean"]).lower(),)]
    columns = data["head"]["vars"]
    result = [tuple(normal(row.get(column, {}).get("value", "")) for column in columns)
              for row in data["results"]["bindings"]]
    return columns, result


def verify(endpoint, output=None, load=False):
    endpoint = endpoint.rstrip("/")
    parsed = urllib.parse.urlparse(endpoint)
    if parsed.scheme not in ("http", "https") or not parsed.netloc or not parsed.path.startswith("/repositories/"):
        raise ValueError("Use a repository endpoint such as http://localhost:7200/repositories/flightdispatch")
    if load:
        _, populated = query(endpoint, 'ASK { ?s ?p ?o . FILTER(STRSTARTS(STR(?s), "https://krr.example.org/fd/data/")) }')
        if populated == [("true",)]:
            raise ValueError("Repository already contains SkyGraph data. Use verification without --load; this helper will not reset data.")
        for path in ("Ontology/flight_dispatch_ontology.ttl", "RDF_Knowledge_Graph/flight_dispatch_kg.ttl"):
            request(endpoint + "/statements", (ROOT / path).read_bytes(), "text/turtle", "*/*")
        rules = (ROOT / "SPARQL_Queries/rules/run_all_rules.ru").read_bytes()
        request(endpoint + "/statements", rules, "application/sparql-update", "*/*")
    tbox, abox = load_graphs()
    expected = compute_all(Reasoner(tbox, abox).run().g)
    output = Path(output or ROOT / "Results/graphdb")
    output.mkdir(parents=True, exist_ok=True)
    checks = []
    for path in sorted((ROOT / "SPARQL_Queries").glob("*.rq")):
        key = path.name[:3]
        columns, got = query(endpoint, path.read_text(encoding="utf-8"))
        head, rows = expected[key]
        wanted = Counter(tuple(normal(v) for v in row) for row in rows)
        actual = Counter(tuple(normal(v) for v in row) for row in got)
        passed = len(columns) == len(head) and actual == wanted
        checks.append(dict(query=path.name, passed=passed, rows=len(got),
                           missing=list((wanted-actual).elements()), unexpected=list((actual-wanted).elements())))
        with (output / (key + ".csv")).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream); writer.writerow(columns); writer.writerows(got)
        print(key, "PASS" if passed else "FAIL", len(got), "rows", flush=True)
    result = dict(endpoint=endpoint, dataset_sha256=fingerprint(), queries=checks,
                  passed=all(c["passed"] for c in checks), source="Actual responses from the specified GraphDB endpoint")
    (output / "verification.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = ["# Actual GraphDB verification", "", "Endpoint: " + endpoint, "", "| Query | Result | Rows |", "|---|---|---|"]
    lines += [f"| {c['query']} | {'PASS' if c['passed'] else 'FAIL'} | {c['rows']} |" for c in checks]
    (output / "verification.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", default="http://localhost:7200/repositories/flightdispatch")
    parser.add_argument("--load", action="store_true", help="Import schema/data/rules only into an empty project repository with OWL2-RL enabled")
    args = parser.parse_args()
    try:
        result = verify(args.endpoint, load=args.load)
    except (ValueError, URLError, HTTPError, OSError, KeyError) as error:
        parser.exit(2, f"GraphDB verification not completed: {type(error).__name__}: {error}\nStart GraphDB and create/select the repository; see COMPLETION_GUIDE.md.\n")
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
