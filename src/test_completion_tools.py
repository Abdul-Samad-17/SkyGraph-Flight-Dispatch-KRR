"""Contract checks for GraphDB verification, submission gates and secret-free packaging."""
import contextlib
import io
import json
import tempfile
import threading
import unittest
import urllib.parse
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from grounded_qa import KnowledgeQA
from graphdb_verify import verify
from package_submission import package
from submission_check import check


class CompletionToolsTests(unittest.TestCase):
    def test_graphdb_client_contract_against_local_sparql_fixture(self):
        graph = KnowledgeQA().graph
        class Fixture(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                sparql = urllib.parse.parse_qs(body.decode())["query"][0]
                result = graph.query(sparql)
                if result.type == "ASK":
                    data = {"boolean": bool(result.askAnswer)}
                else:
                    variables = [str(v) for v in result.vars]
                    bindings = [{name: {"type": "literal", "value": str(value)} for name, value in zip(variables, row) if value is not None} for row in result]
                    data = dict(head={"vars": variables}, results={"bindings": bindings})
                raw = json.dumps(data).encode()
                self.send_response(200); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)
        server = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        worker = threading.Thread(target=server.serve_forever, daemon=True); worker.start()
        try:
            with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
                report = verify(f"http://127.0.0.1:{server.server_port}/repositories/fixture", directory)
                self.assertTrue(report["passed"])
                self.assertEqual(len(report["queries"]), 16)
        finally:
            server.shutdown(); server.server_close(); worker.join(timeout=5)

    def test_graphdb_loader_refuses_to_overwrite_populated_project(self):
        with patch("graphdb_verify.query", return_value=(["ask"], [("true",)])), \
             patch("graphdb_verify.request") as writer:
            with self.assertRaisesRegex(ValueError, "already contains"):
                verify("http://localhost:7200/repositories/flightdispatch", load=True)
            writer.assert_not_called()

    def test_submission_gate_does_not_accept_prepared_runs_or_template_text(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Report").mkdir()
            (root / "Report/TEAM_CONTRIBUTIONS.md").write_text('Status: PENDING_TEAM_CONFIRMATION\nAfter confirmation use `Status: CONFIRMED_BY_TEAM`.', encoding="utf-8")
            (root / "Results/llm_comparison/prepared").mkdir(parents=True)
            (root / "Results/llm_comparison/prepared/comparison.json").write_text(json.dumps({"complete": True, "rows": [1]*10}))
            result = check(root, write=False)
            by_name = {r["item"]: r for r in result["items"]}
            self.assertFalse(by_name["Team-confirmed contributions"]["passed"])
            self.assertFalse(by_name["Real ten-CQ Anthropic experiment"]["passed"])
            self.assertFalse(result["ready"])

    def test_package_excludes_secrets_caches_and_verifies_embedded_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "src").mkdir(); (root / "src/app.py").write_text("print('test fixture')\n")
            (root / ".venv").mkdir(); (root / ".venv/secret.txt").write_text("not a project file")
            (root / ".env").write_text("unit-test-only-value")
            (root / ".env.example").write_text("ANTHROPIC_API_KEY=\n")
            with patch("package_submission.ROOT", root), contextlib.redirect_stdout(io.StringIO()):
                report = package()
            with zipfile.ZipFile(report["archive"]) as archive:
                names = archive.namelist()
                self.assertNotIn("SkyGraph_Iteration2/.env", names)
                self.assertFalse(any(".venv" in n for n in names))
                self.assertIn("SkyGraph_Iteration2/.env.example", names)
                manifest = json.loads(archive.read("SkyGraph_Iteration2/PACKAGE_MANIFEST.json"))
                self.assertIn("src/app.py", manifest)
                self.assertTrue(report["verified"])


if __name__ == "__main__":
    unittest.main()
