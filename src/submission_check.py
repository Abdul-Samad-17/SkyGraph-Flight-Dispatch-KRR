"""Check artifacts and external-evidence records; never fabricate completion."""
import argparse
import json
import re
from pathlib import Path
from datetime import datetime, timezone
from data_access import ROOT, fingerprint


SCREENSHOTS = ("01_dashboard_operations", "02_dashboard_knowledge", "03_dashboard_hybrid", "04_dashboard_evaluation",
               "05_graphdb_repository", "06_graphdb_import", "07_graphdb_query_q09", "08_graphdb_inference",
               "09_graphdb_visual_graph", "10_protege_hierarchy", "11_protege_properties", "12_protege_reasoner",
               "13_anthropic_comparison", "14_source_to_graph", "15_three_inferred_facts", "16_unseen_question",
               "17_insufficient_evidence", "18_runtime_query_change", "19_github_revision")


def read(path):
    path = Path(path)
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (OSError, ValueError):
        return {}


def check(root=ROOT, write=True):
    root = Path(root)
    items = []
    def add(name, ok, detail):
        items.append(dict(item=name, passed=bool(ok), detail=detail))
    current = fingerprint()
    for path in ("README.md", "COMPLETION_GUIDE.md", "DEMO_AND_VIVA.md", "requirements.txt", "Start_Dashboard.cmd",
                 "Dashboard/index.html", "Dashboard/app.js", "Dashboard/styles.css", "Dashboard/assets/world.geojson",
                 "Report/ITERATION_2_IMPLEMENTATION.md", "Results/phase2_embedding_results.json", "Results/models/transe.npz",
                 "Results/sparql/verification.json", "Results/source_audit.json", "Results/protege_combined.ttl"):
        add(path, (root / path).is_file() and (root / path).stat().st_size > 0, "Required project artifact present")
    verification = read(root / "Results/verification_summary.json")
    add("Offline verification", verification.get("passed") and verification.get("dataset_sha256") == current,
        f"Last recorded suite: {verification.get('tests_count', 'unknown')} tests; fingerprint must match current sources")
    sparql = read(root / "Results/sparql/verification.json")
    add("Actual local SPARQL parity", sparql.get("pass") and len(sparql.get("queries", [])) == 16 and sparql.get("dataset_sha256") == current,
        "Actual 16-query execution and rule parity for this dataset")
    candidates = []
    for path in sorted((root / "Results/llm_comparison").glob("run-*/comparison.json"), reverse=True):
        data = read(path)
        if data.get("requested_live") and data.get("experiment_complete") and len(data.get("rows", [])) == 10 and data.get("dataset_sha256") == current:
            candidates.append(str(path.relative_to(root)))
    add("Real ten-CQ Anthropic experiment", bool(candidates), candidates[0] if candidates else "No complete matching real model run; prepared data is excluded")
    graphdb = read(root / "Results/graphdb/verification.json")
    add("Actual GraphDB query run", graphdb.get("passed") and len(graphdb.get("queries", [])) == 16 and graphdb.get("dataset_sha256") == current,
        "Requires real endpoint results; local RDFLib verification alone does not satisfy this evidence item")
    for name in SCREENSHOTS:
        matches = [p for folder in (root / "Evidence", root / "DELIVERABLES/SCREENSHOTS_READY")
                   for ext in ("png", "jpg", "jpeg") for p in folder.glob(name + "." + ext) if p.stat().st_size > 0]
        add("Screenshot " + name, bool(matches), "Presence only; inspect content, readability, dates and application context manually")
    metadata = read(root / "Report/submission_metadata.json")
    add("Consolidated PDF", (root / "DELIVERABLES/FINAL_REPORT.pdf").is_file(), "Export the completed Word report here; blank-space previews do not qualify")
    add("Instructor invitation recorded", metadata.get("instructor_invitation_sent") is True,
        "Owner must invite mehreenjavaid75-collab before 29 November 2026 23:55 PKT; self-attestation only")
    add("All GitHub usernames", len(metadata.get("team", {})) == 3 and all(metadata.get("team", {}).values()),
        "Shaheed username intentionally pending until supplied")
    add("Final report personally reviewed", metadata.get("final_report_reviewed") is True,
        "Confirm every screenshot, actual model answer, citation and source hash; self-attestation only")
    add("Live laptop rehearsal", metadata.get("live_demo_rehearsed") is True,
        "Live tools, instructor-style question, abstention, three proofs and runtime query edit; video is optional")
    contributions = root / "Report/TEAM_CONTRIBUTIONS.md"
    text = contributions.read_text(encoding="utf-8") if contributions.exists() else ""
    add("Team-confirmed contributions", bool(re.search(r"(?m)^Status:\s*CONFIRMED_BY_TEAM\s*$", text)),
        "Self-attestation only; all three members must confirm actual work and understand the viva")
    result = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(), dataset_sha256=current,
                  ready=all(i["passed"] for i in items), passed=sum(i["passed"] for i in items), total=len(items),
                  items=items, limitations="Artifact presence and recorded outcomes are checked; screenshot authenticity, personal understanding, submission upload and external source authority are not certified.")
    if write:
        (root / "Results/submission_readiness.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        lines = ["# Submission readiness", "", f"{result['passed']} / {result['total']} recorded checks passed. Ready: {result['ready']}.", "", result["limitations"], "", "| Item | Status | Detail |", "|---|---|---|"]
        lines += [f"| {i['item']} | {'PRESENT / PASSED' if i['passed'] else 'PENDING'} | {i['detail']} |" for i in items]
        (root / "Results/submission_readiness.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    result = check()
    for item in result["items"]:
        print(("PASS " if item["passed"] else "PENDING ") + item["item"])
    print(f"Recorded readiness: {result['passed']}/{result['total']}. Read COMPLETION_GUIDE.md for every remaining action.")
    raise SystemExit(0 if result["ready"] else 1)
