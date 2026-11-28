"""Rebuild and verify current CSV data without resetting sources or submitted reports."""
import argparse
import json
import re
import subprocess
import sys
import time
from data_access import ROOT, fingerprint


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visuals", action="store_true", help="Regenerate static maps (requires requirements-visuals.txt)")
    parser.add_argument("--skip-training", action="store_true", help="Verify core and QA without training embeddings")
    args = parser.parse_args()
    # Do not reset CSVs with make_dataset.py or overwrite submitted Word reports.
    steps = [["build_kg.py"], ["reasoner.py"], ["expected_results.py"], ["generate_reports.py"], ["sparql_verify.py"]]
    if not args.skip_training:
        steps.append(["embeddings.py"])
    steps += [["evaluate.py"], ["demo_transcripts.py"], ["grounded_qa.py", "--compare"], ["prepare_protege.py"]]
    if args.visuals:
        steps.extend([["make_visuals.py"], ["plot_phase2.py"]])
    results = []
    for step in steps:
        print("==> " + " ".join(step), flush=True)
        start = time.monotonic()
        process = subprocess.run([sys.executable, str(ROOT / "src" / step[0]), *step[1:]], cwd=ROOT)
        results.append(dict(step=" ".join(step), exit_code=process.returncode,
                            seconds=round(time.monotonic() - start, 3)))
        if process.returncode:
            break
    tests_count = None
    if all(r["exit_code"] == 0 for r in results):
        process = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "src", "-p", "test*.py"], cwd=ROOT,
                                 capture_output=True, text=True)
        test_log = process.stdout + process.stderr
        (ROOT / "Results/test_results.txt").write_text(test_log, encoding="utf-8")
        print(test_log, end="")
        match = re.search(r"Ran (\d+) tests", test_log)
        tests_count = int(match.group(1)) if match else None
        results.append(dict(step="unittest discover", exit_code=process.returncode))
    passed = all(r["exit_code"] == 0 for r in results)
    summary = dict(passed=passed, tests_count=tests_count, dataset_sha256=fingerprint(), python=sys.version, steps=results,
                   live_llm_experiment="not part of offline rebuild; invoke grounded_qa.py --compare --live explicitly")
    (ROOT / "Results/verification_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    from build_iteration2_report import main as build_report
    build_report()
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
