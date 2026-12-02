"""Actual HTTP contract tests for dashboard data, domain actions and local isolation."""
import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

from dashboard import create_server


class DashboardHTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        cls.token = cls.server.service.token

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, path, body=None, headers=None):
        configured = dict(headers or {})
        if body is not None:
            configured.setdefault("X-SkyGraph-Token", self.token)
            configured.setdefault("Content-Type", "application/json")
        request = Request(self.base + path, data=json.dumps(body).encode() if body is not None else None, headers=configured)
        with urlopen(request, timeout=10) as response:
            raw = response.read()
            return json.loads(raw) if "application/json" in response.headers.get("Content-Type", "") else raw

    def test_snapshot_reflects_real_graph_and_never_returns_api_credentials(self):
        result = self.request("/api/snapshot")
        self.assertEqual(len(result["airports"]), 38)
        self.assertEqual(len(result["segments"]), 153)
        self.assertEqual(sum(s["blocked"] for s in result["segments"]), 45)
        self.assertEqual(len(result["queries"]), 16)
        self.assertEqual(len(result["cqs"]), 10)
        self.assertNotIn("ANTHROPIC_API_KEY", json.dumps(result))

    def test_route_runs_engine_and_returns_revalidated_legs(self):
        result = self.request("/api/route", dict(origin="KHI", destination="DXB", aircraft="B737-800"))
        self.assertEqual(result["codes"], ["KHI", "UET", "DXB"])
        self.assertTrue(result["revalidation"]["valid"])
        self.assertEqual(result["total_km"], 1861.0)

    def test_closed_airport_and_unknown_inputs_do_not_invent_routes(self):
        result = self.request("/api/route", dict(origin="ISB", destination="GIL", aircraft="ATR72-600"))
        self.assertEqual(result["status"], "no_route")
        for bad in (dict(origin="ZZZ", destination="DXB", aircraft="B737-800"),
                    dict(origin="KHI", destination="DXB", aircraft="B737-800", avoid=["unknown"])):
            with self.assertRaises(HTTPError) as error:
                self.request("/api/route", bad)
            self.assertEqual(error.exception.code, 400)

    def test_actual_sparql_and_formal_question_results(self):
        query = self.request("/api/query", dict(id="q09"))
        self.assertEqual(len(query["rows"]), 12)
        self.assertIn("SELECT", query["sparql"])
        grounded = self.request("/api/question", dict(cq="CQ7", live=False))
        self.assertEqual(len(grounded["accepted_rows"]), 12)
        self.assertIn("KG-only", grounded["answer_source"])

    def test_query_catalog_rejects_arbitrary_query_or_update_text(self):
        with self.assertRaises(HTTPError) as error:
            self.request("/api/query", dict(id="DELETE WHERE { ?s ?p ?o }"))
        self.assertEqual(error.exception.code, 400)

    def test_novel_link_proposals_include_real_rejection_causes(self):
        result = self.request("/api/links", dict(origin="ISB", aircraft="ATR72-600", k=5))
        self.assertEqual(len(result["suggestions"]), 5)
        self.assertTrue(any(not r["accepted"] and r["reasons"] for r in result["suggestions"]))
        self.assertTrue(all(r["status"] == "hypothesis_only" for r in result["suggestions"]))

    def test_http_writes_require_token_and_matching_origin(self):
        for headers in ({"X-SkyGraph-Token": "wrong"}, {"Origin": "https://untrusted.example"}):
            with self.assertRaises(HTTPError) as error:
                self.request("/api/route", {}, headers)
            self.assertEqual(error.exception.code, 403)

    def test_host_and_download_paths_are_restricted(self):
        for path in ("/download?path=.env", "/download?path=../.env", "/..%2f.env"):
            with self.assertRaises(HTTPError) as error:
                self.request(path)
            self.assertEqual(error.exception.code, 403)
        with self.assertRaises(HTTPError) as error:
            self.request("/api/health", headers={"Host": "untrusted.example"})
        self.assertEqual(error.exception.code, 403)

    def test_missing_llm_configuration_is_not_a_successful_experiment(self):
        with patch("dashboard.llm.available", return_value=False):
            with self.assertRaises(HTTPError) as error:
                self.request("/api/compare", {})
            self.assertEqual(error.exception.code, 400)
            self.assertIsNone(self.server.service.job)

    def test_entity_facts_and_readiness_are_evidence_not_fabricated_completion(self):
        facts = self.request("/api/entity?code=ISB")["facts"]
        self.assertTrue(any(f["kind"] == "explicit" for f in facts))
        self.assertTrue(any(f["kind"] == "inferred" for f in facts))
        readiness = self.request("/api/readiness")
        self.assertEqual(len(readiness["evidence"]), 13)
        self.assertTrue(all(e["verification"].startswith("file presence only") for e in readiness["evidence"]))

    def test_static_app_and_real_artifacts_are_served(self):
        self.assertIn(b"Dispatch control", self.request("/"))
        self.assertIn(b"'use strict'", self.request("/app.js"))
        self.assertIn(b"Executed SPARQL verification", self.request("/download?path=Results/sparql/verification.md"))


if __name__ == "__main__":
    unittest.main()
