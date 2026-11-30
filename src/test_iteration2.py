"""Regression checks for hidden-edge leakage, real SPARQL and LLM claim auditing."""
import csv
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np

import embeddings as emb
import independent_check as ic
import llm
from data_access import DATA
from routing import DispatchKG, F, FDR
from copilot import Copilot
from grounded_qa import KnowledgeQA, BENCHMARK, score_response, run_comparison
from sparql_verify import verify


class Iteration2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kg = DispatchKG()
        cls.data = emb.prepare(cls.kg)
        cls.model = emb.train(cls.kg, cls.data, epochs=8)
        cls.qa = KnowledgeQA()

    def test_disjoint_undirected_splits_and_no_training_leakage(self):
        data = self.data
        groups = [{frozenset(e) for e in data[k]} for k in ("train", "validation", "test")]
        self.assertFalse(groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2])
        self.assertEqual(set.union(*groups), {frozenset(e) for e in data["edges"]})
        for a, b in data["validation"] + data["test"]:
            for h, t in ((a, b), (b, a)):
                self.assertNotIn((data["eid"][h], 0, data["eid"][t]), data["triples"])
        self.assertFalse(any(o == F("HubAirport") or "segment-" in str(o) or r == "networkReachable"
                             for _, r, o in data["side"]))

    def test_split_preserves_original_low_degree_and_training_coverage(self):
        from collections import Counter
        original = Counter(n for e in self.data["edges"] for n in e)
        observed = Counter(n for e in self.data["train"] for n in e)
        self.assertTrue(all(observed[n] >= min(2, d) for n, d in original.items()))
        self.assertEqual(self.data["test"], emb.prepare(self.kg)["test"])

    def test_negative_samples_are_typed_and_exclude_training_positives(self):
        triples = [(0, 0, 1), (1, 0, 0), (2, 0, 1), (1, 0, 2), (0, 1, 3), (1, 1, 4)]
        choices = emb.TransE.negative_choices(triples, [0, 1, 2])
        for positive, candidates in choices.items():
            for negative in candidates:
                self.assertNotIn(negative, triples)
                h, r, t = negative
                if r == 0:
                    self.assertNotEqual(h, t)
                    self.assertTrue(h in (0, 1, 2) and t in (0, 1, 2))
                else:
                    self.assertIn(h, (0, 1))
                    self.assertIn(t, (3, 4))

    def test_filtered_average_tie_ranking(self):
        metrics = emb.ranking_metrics([("a", "b")], ["a", "b", "c"], [("a", "b")], lambda a, b: 0)
        self.assertAlmostEqual(metrics["MRR"], 1 / 1.5, places=5)
        self.assertEqual(metrics["queries"], 2)
        self.assertEqual(metrics["Hits@1"], 0)

    def test_saved_model_roundtrip_and_dataset_drift_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.npz"
            emb.save_model(path, self.model, self.data, {"epochs": 8})
            restored, meta = emb.load_model(path)
            np.testing.assert_array_equal(restored.E, self.model.E)
            np.testing.assert_array_equal(restored.R, self.model.R)
            self.assertEqual(meta["entities"], self.data["entities"])
            with patch("embeddings.fingerprint", return_value="changed"):
                with self.assertRaisesRegex(ValueError, "Dataset changed"):
                    emb.load_model(path)

    def test_novel_candidates_exclude_full_network_and_never_mutate_kg(self):
        before = self.kg.g.all()
        result = emb.suggest_links(self.kg, self.model, self.data["eid"], self.data["airports"], self.data["train"], "ISB", "ATR72", k=50)
        for candidate in result["suggestions"]:
            self.assertNotIn(frozenset((self.kg.airports["ISB"], self.kg.airports[candidate["airport"]])), self.kg.seg_by_pair)
            self.assertEqual(candidate["accepted"], not candidate["reasons"])
        self.assertTrue(all(r["accepted"] for r in result["feasible_suggestions"]))
        self.assertEqual(self.kg.g.all(), before)

    def test_symbolic_filter_reads_csv_polygons_not_generator_constants(self):
        kg = DispatchKG()
        with patch("embeddings.polygons", return_value={}) as loader:
            why = emb.symbolic_check(kg, kg.airports["KHI"], kg.airports["DXB"], kg.find_aircraft("B737"))
            loader.assert_called_once()
        self.assertEqual(why, [])
        self.assertTrue(emb.symbolic_check(self.kg, self.kg.airports["KHI"], self.kg.airports["DXB"], self.kg.find_aircraft("B737")))

    def test_independent_checker_uses_changed_csv_values(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            for source in DATA.glob("*.csv"):
                (directory / source.name).write_bytes(source.read_bytes())
            path = directory / "airports.csv"
            with path.open(newline="", encoding="utf-8") as stream:
                reader = csv.DictReader(stream)
                fields, rows = reader.fieldnames, list(reader)
            for row in rows:
                if row["iata"] == "KHI":
                    row["operational"] = "false"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            result = ic.compute(directory)
            self.assertFalse(result["IA"]["KHI"][7])
            self.assertFalse(any("OPKC" in segment for segment, _ in result["feasible"]))

    def test_csv_validator_rejects_bad_endpoints_and_nonfinite_coordinates(self):
        from validate_data import validate_dataset
        self.assertEqual(validate_dataset(), [])
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            for source in DATA.glob("*.csv"):
                (directory / source.name).write_bytes(source.read_bytes())
            path = directory / "airports.csv"
            path.write_text(path.read_text(encoding="utf-8").replace("33.5607", "nan"), encoding="utf-8")
            segment_path = directory / "segments.csv"
            with segment_path.open("a", encoding="utf-8") as stream:
                stream.write("\nXXXX,XXXX\n")
            errors = validate_dataset(directory)
            self.assertTrue(any("latitude" in e for e in errors))
            self.assertTrue(any("invalid endpoints" in e for e in errors))

    def test_actual_sparql_and_update_rule_parity(self):
        with tempfile.TemporaryDirectory() as directory:
            report = verify(directory)
            self.assertTrue(report["pass"], report)
            q09 = next(q for q in report["queries"] if q["query"].startswith("q09"))
            self.assertEqual(q09["engines"]["owlrl_sparql_rules"]["rows"], 12)

    def test_ten_cqs_retrieve_actual_queries_and_match_reference(self):
        self.assertEqual(len(set(cq for cq, _ in BENCHMARK)), 10)
        for cq, _ in BENCHMARK:
            packet = self.qa.retrieve(cq)
            self.assertIn("actual RDFLib", packet["retrieval_method"])
            self.assertEqual(self.qa.resolve(packet["question"]), cq)
        with self.assertRaises(ValueError):
            self.qa.resolve("random unsupported request")

    def faithful_response(self, packet):
        return json.dumps(dict(rows=packet["rows"], evidence_ids=[e["id"] for e in packet["evidence"]], explanation=""))

    def test_llm_row_and_citation_auditing_rejects_missing_extra_and_invented(self):
        packet = self.qa.retrieve("CQ1")
        good = json.loads(self.faithful_response(packet))
        self.assertTrue(score_response(json.dumps(good), packet)["correct"])
        for malformed in ("not JSON", '{"rows": [1]}', '{"rows": [[{}]]}', '[]'):
            self.assertFalse(score_response(malformed, packet)["correct"])
        missing = dict(good, rows=good["rows"][:-1])
        self.assertFalse(score_response(json.dumps(missing), packet)["correct"])
        duplicate = dict(good, rows=good["rows"] + [good["rows"][0]])
        self.assertFalse(score_response(json.dumps(duplicate), packet)["correct"])
        uncited = dict(good, evidence_ids=["E999"])
        self.assertFalse(score_response(json.dumps(uncited), packet)["evidence_valid"])

    def test_grounded_application_accepts_verified_claims_and_falls_back(self):
        packet = self.qa.retrieve("CQ1")
        for text, expected in ((self.faithful_response(packet), "LLM tabular"), ("not JSON", "KG fallback")):
            with patch("grounded_qa.llm.ask_result", return_value=dict(status="success", text=text)):
                result = self.qa.answer("CQ1")
            self.assertTrue(result["answer_source"].startswith(expected))
            self.assertEqual(len(result["accepted_rows"]), 10)

    def test_llm_missing_config_and_transport_failure_are_explicit(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(llm.available())
            self.assertEqual(llm.ask_result("system", "question")["status"], "not_configured")
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "unit-test-only", "LLM_MODEL": "test-model"}), \
             patch("llm.urllib.request.urlopen", side_effect=TimeoutError):
            self.assertEqual(llm.ask_result("system", "question")["status"], "api_error")

    def test_paired_experiment_never_scores_failed_calls_as_correct(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_comparison(live=True, output=directory,
                                    client=lambda *args: dict(status="api_error", text=None, error="mock transport"), verbose=False)
            self.assertTrue(result["complete"])
            self.assertFalse(result["experiment_complete"])
            self.assertIsNone(result["summary"]["llm_only"]["accuracy"])
            self.assertEqual(len(result["rows"]), 10)
            self.assertTrue(all(r[s]["score"] is None for r in result["rows"] for s in ("llm_only", "llm_plus_kg")))
            for row in result["rows"]:
                self.assertNotIn("KG EVIDENCE", row["llm_only"]["user_prompt"])
                self.assertIn("KG EVIDENCE", row["llm_plus_kg"]["user_prompt"])

    def test_provenance_has_explicit_leaves_and_no_generated_premises(self):
        examples = self.qa.provenance_examples()
        def check(node):
            self.assertIn(node["kind"], ("explicit", "inferred", "reference_to_previous_derivation"))
            if node["kind"] == "inferred":
                self.assertTrue(node["premises"])
                for p in node["premises"]:
                    check(p)
        self.assertEqual(len(examples), 3)
        for example in examples:
            check(example["proof"])

    def test_guard_rejects_unknown_airport_and_negation_bypass(self):
        cp = Copilot(self.kg)
        base = cp.answer("Route from Karachi to Dubai for a B737-800", use_llm=False)
        for text in ("Fly KHI-ZZZ-DXB.", "Do not worry; fly KHI-DXB direct.", "It is not raining but fly KHI-DXB direct."):
            self.assertFalse(cp.validate_text(text, base, base["draft"])["valid"], text)


if __name__ == "__main__":
    unittest.main()
