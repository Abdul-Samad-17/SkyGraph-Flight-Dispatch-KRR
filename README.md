# SkyGraph Flight Dispatch Knowledge System

SkyGraph is an academic knowledge graph application that removes infeasible airports and route segments before route search. Iteration 2 adds reproducible TransE experiments, symbolic filtering of novel-link hypotheses, actual SPARQL verification, and an Anthropic-grounded question-answering workflow.

Team: Huzaifa Mudassar (24i-0050), Abdul Samad (24i-0095), Shaheed Khan (24i-0037). Existing contribution statements are historical; confirm actual Iteration 2 contributions before submission.

Start with the [progress log](ITERATION_2_PROGRESS.md), [source audit and requirements](REVIEW_AND_REQUIREMENTS.md), and [current implementation report](Report/ITERATION_2_IMPLEMENTATION.md). The original Word/PDF/LaTeX reports and master handbook document earlier work.

## Final report and personal completion

The 29 November brief requires **only one consolidated PDF in Classroom**, due 29 November 2026 at 11:55 PM PKT. Full source and artifacts belong on GitHub. Start with [COMPLETION_GUIDE.md](COMPLETION_GUIDE.md) for API setup, instructor invitation to `mehreenjavaid75-collab`, live laptop rehearsal (video optional) and genuine team confirmation.

Actual GraphDB 11.5.1 endpoint verification now passes all sixteen queries. Protégé 5.6.9 HermiT classification and application screenshots are recorded in Evidence/. Live Anthropic measurements are still pending credentials.

Generate the consolidated PDF after committing the source revision:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-report.txt
.\.venv\Scripts\python.exe src/build_final_report.py
.\.venv\Scripts\python.exe src/submission_check.py
```

The PDF is written to `outputs/SkyGraph_Consolidated_Report.pdf`. It identifies the current source commit and incorporates actual matching live comparison artifacts when available. The portable ZIP is a backup, not the Classroom submission. Review all pending items before uploading.

## Current evidence

- 2,105 explicit instance triples, 259 schema triples and 3,048 materialised inferences.
- All 16 actual SPARQL queries match the corrected reference on two materialisation paths; SPARQL Update rules match the Python rules and are idempotent.
- 65 automated tests pass; the deterministic dispatcher answers 12/12 benchmark requests correctly.
- TransE test MRR across seeds 7/17/27: **0.346 ± 0.032**. Degree popularity scores **0.503**, random **0.200**. These are small curated-graph results, not evidence that TransE is the strongest predictor.
- Rules reject **692/1128 (61.35%)** raw top-five novel proposals. Accepted predictions remain hypotheses outside the routing graph.
- The ten-CQ paired Anthropic experiment is **implemented and prepared, not measured**. No API key or model was configured during this build.

## Install and verify

Tested with Python 3.13.7. Use Python 3.13 for the pinned dependency set. The original dispatcher is standard-library Python; embeddings, real SPARQL and formal-CQ QA use the requirements below.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/run_everything.py
```

On Linux/macOS activate with `source .venv/bin/activate`. If PowerShell activation is disabled, run `.\.venv\Scripts\python.exe` directly instead of `python`.

The rebuild validates the current CSVs, regenerates RDF/rules/results, executes SPARQL, trains the models, prepares the offline experiment, runs tests, and generates the current Markdown report. It does not call an LLM, reset edited CSVs, or rewrite submitted Word reports.

```powershell
# Optional static maps and experiment figures
python -m pip install -r requirements-visuals.txt
python src/run_everything.py --visuals

# Test suite alone
python -m unittest discover -s src -p "test*.py"
```

`Results/verification_summary.json` and `Results/test_results.txt` record the last rebuild. GitHub Actions runs the offline workflow; it has been configured locally but no remote Actions run is claimed.

## Demo the application

Run from the repository directory. All commands below work offline with the shipped trained artifact.

```powershell
python src/app.py dispatch "Find an alternate route from Karachi to Dubai for a B737-800"
python src/app.py dispatch "Diversion candidates for scenario S1"
python src/app.py catalog
python src/app.py question CQ7
python src/app.py links ISB --aircraft ATR72
```

Expected dispatch example: KHI–UET–DXB, 1861.0 km; the direct KHI–DXB segment is blocked by fictional Restricted Zone Alpha. CQ7 returns **12** valid two-leg ISB–DXB routes. The old Python reference incorrectly returned 30; the query was correct.

The dispatcher supports free-form route/diversion requests and displays equivalent SPARQL templates. It retrieves through indexed RDF traversal. The formal-CQ mode actually executes SPARQL for ten catalog questions and returns result rows with evidence IDs. It accepts a CQ ID or the exact catalog question; it does not claim arbitrary text-to-SPARQL capability.

## Configure Anthropic and run the real comparison

Use an available model ID from your Anthropic account. Credentials are read from the process environment; `.env.example` is a template and is not automatically loaded.

```powershell
$env:ANTHROPIC_API_KEY = "your-key"
$env:LLM_MODEL = "your-available-model-id"

python src/app.py question CQ5 --live
python src/app.py dispatch "Route from Karachi to Dubai for a B737-800" --live
python src/grounded_qa.py --compare --live
```

The comparison makes **20 API calls**: ten original CQs, each with and without KG context. Both settings use the same model/settings and structured answer schema. Each timestamped run under `Results/llm_comparison/` retains full responses, prompts, usage, failure status, exact answer correctness, precision/recall and evidence checks. It checkpoints after every pair. `--output PATH` can select a separate experiment directory.

Offline preparation lives under `Results/llm_comparison/prepared/`; it never overwrites live measurements. API errors are not scored as successful model answers. Review raw generated explanations before writing the experimental discussion. No claims about LLM improvement are supported until real calls are completed.

Formal-CQ model answers are accepted only when their complete tabular claims and citations match retrieval. Free-form generated prose is not displayed as verified fact. The routing copilot's older free-text guard is heuristic; it is not a general hallucination detector.

## Inspect or retrain the modern KG component

```powershell
python src/embeddings.py
python src/embeddings.py --suggest ISB --aircraft ATR72
python src/sparql_verify.py
python src/grounded_qa.py CQ10 --json
```

Training hides both directions of an undirected edge together, preserves observed node coverage, and selects among four predefined configurations using validation MRR. Three independent splits report mean and population standard deviation. Static side facts exclude full-network hub labels and other topology-derived features. Evaluation includes random, popularity, geographic and common-neighbor baselines plus a connectivity-only ablation. The JSON result stores exact splits and parameters.

Novel proposals exclude all existing graph links. The saved `.npz` includes entity mappings, splits and a dataset/ontology fingerprint; inference refuses stale models. Feasibility checks cover range, runway, operational status and current CSV polygons. They never create a new `RouteSegment` or approve real flights.

## Artifact guide

| Location | Purpose |
|---|---|
| Dataset/, Ontology/, RDF_Knowledge_Graph/ | Existing curated sources, schema, rebuilt facts and inferences |
| SPARQL_Queries/ | 16 real queries and R0–R6 Update rules |
| Results/sparql/ | Actual executed query CSVs and two-engine verification |
| Results/csv/ | Independently computed reference rows |
| Results/phase2_embedding_results.json and .md | Revised modern-KG measurements and full protocol |
| Results/models/transe.npz | Saved seed-7 validation-selected model |
| Results/phase3_evaluation.* | Deterministic dispatcher evaluation; not LLM measurements |
| Results/llm_comparison/prepared/ | Ten prepared pairs and three explicit/inferred proof examples |
| Visualization/phase2_*.png | Measured ranking comparison and learning curves |
| Report/ITERATION_2_IMPLEMENTATION.md | Current report, reproducible from JSON results |
| Report/AI3001_* and KRR_Project.pdf | Historical report artifacts; not regenerated |
| src/build_iteration2_report.py | Current report generator |
| src/build_report.py, src/make_dataset.py | Legacy generation tools; outside the revised workflow |

`make_dataset.py` resets CSVs to the original hard-coded data. `build_report.py` targets historical report templates and the old result schema; use `build_iteration2_report.py` for current work. [GraphDB](GRAPHDB_GUIDE.md) and [Protege](PROTEGE_GUIDE.md) guides remain available for actual GUI verification.

## Work still requiring external evidence

Complete the real Anthropic comparison, confirm source data against authoritative aviation datasets, obtain any required GraphDB/Protege screenshots, confirm each member's actual contribution and prepare the live viva. The progress log tracks these items. No GitHub push, submission or deployment was performed.

This is an academic prototype with curated values, fictional hazards and simplified range/runway/geometry assumptions. Live feeds, 4D trajectories, ETOPS/MEL, GNNs and operational flight planning remain outside this implementation.


## Live demo update 29 November

The instructor now requires live execution. A recording is optional contingency material and cannot replace the demo. Use [LIVE_DEMO_AND_SCREENSHOTS.md](LIVE_DEMO_AND_SCREENSHOTS.md) for the exact live sequence and all twenty screenshot slots. [DEMO_DESK_REFERENCE.md](DEMO_DESK_REFERENCE.md) explains the TBox/ABox conceptual design. The clean DELIVERABLES folder contains the editable report, matching preview, instructions and conceptual reference; the code ZIP is a backup.

```powershell
python src/live_demo.py preflight
python src/live_demo.py trace --airport OPIS
python src/live_demo.py proofs --compact
python src/live_demo.py query --id q09
python src/live_demo.py query --file outputs/runtime_practice.rq
```

Build the editable template with `python src/build_final_report.py --screenshot-placeholders --docx` before inserting images. Do not regenerate over an edited report without a backup. Export the completed document as `DELIVERABLES/FINAL_REPORT.pdf`; only that completed PDF goes to Classroom. The template and review PDFs are not submission-ready.
