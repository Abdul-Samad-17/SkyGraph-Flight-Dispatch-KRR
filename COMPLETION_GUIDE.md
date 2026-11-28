# Latest submission instructions (supersedes earlier packaging advice)

The instructor requires ONE consolidated PDF covering both iterations, due Sunday **29 November 2026, 11:55 PM PKT**. The ZIP is a portable backup, not the Classroom submission.

Already verified locally: all 16 queries against actual GraphDB 11.5.1; ontology and instance import; SPARQL Update rules; Protégé 5.6.9 HermiT classification; screenshots in Evidence/. The live Anthropic comparison is still pending.

## Required personal finishing steps

1. Configure an Anthropic API key and an available model using the secure terminal instructions below. Run the 20-call comparison, inspect all actual answers and unsupported rows, and review the generated explanations for CQ4, CQ5 and CQ10. Never substitute prepared answers for model output.
2. Restart the dashboard in that terminal. Capture the actual completed Evaluation studio as `Evidence/13_anthropic_comparison.jpg`. Review the existing screenshots; recapture only if your final interface/results differ.
3. Have repository owner **Abdul-Samad-17** open GitHub repository Settings > Collaborators > Add people > **mehreenjavaid75-collab** > Add collaborator. Confirm the invitation was sent before the deadline, and ask the instructor to accept if the repo is private. This account currently has push access, not owner administration. Set `instructor_invitation_sent` true in `Report/submission_metadata.json` only after seeing confirmation.
4. Each member records real work and representative commit URLs in `Report/TEAM_CONTRIBUTIONS.md`. Shaheed's username remains intentionally blank until supplied. Use TEAM_WORKFLOW.md for isolated genuine review contributions; no empty commits to imply work.
5. Record a 3–5 minute demo using the short script in DEMO_AND_VIVA.md. On Windows use Snipping Tool > Record > New, select the app area, enable microphone if desired, and start. Show route proof, SPARQL, hybrid results, actual paired evaluation and an unseen question. Hide credentials. Save the recording.
6. Upload that recording to your chosen Drive/YouTube unlisted destination. Give the instructor viewing access, test the link in an appropriate separate session, then enter its URL and actual duration in `Report/submission_metadata.json`. Do not put the video in Classroom.
7. Commit the completed source/results. Publish the branch with `git push -u origin codex/iteration-2`. Check remote CI and verify repository access. Run `python src/build_final_report.py` AFTER the source commit so its exact hash identifies your submitted code.
8. Open `outputs/SkyGraph_Consolidated_Report.pdf`. Resolve every PENDING item, verify all 10 actual paired answers and three explanations, inspect screenshot readability and team details, then run `python src/submission_check.py`. Rebuild the PDF after metadata/result changes.
9. Upload ONLY that PDF before the deadline and verify the uploaded copy. Rehearse the unseen-question viva with the configured model and actual retrieved evidence.

The current PDF is an honest review copy until these personal steps are completed. The PDF builder automatically includes actual timestamped comparison results when available.

---

# SkyGraph complete setup and submission guide

Follow this guide in order. It distinguishes what is already implemented from actions requiring your accounts, installed GUI applications or personal demonstration. Original Iteration 1 submissions remain unchanged. The dashboard is a local Python application; it is not a hosted public website.

## 1 Identify your project folder

The working checkout on this computer is:

```text
C:\Users\Hp\OneDrive\Documents\ChatGPT\KRR_Iteration_2\SkyGraph
```

Open that folder in File Explorer. Type `powershell` into the address bar and press Enter. Commands below run in this folder. If using the ZIP, extract it first and use its SkyGraph folder; do not run code inside the ZIP viewer. Keep a backup of the original supplied files and reports.

## 2 Start the dashboard

Double-click `Start_Dashboard.cmd`. On first run it creates a Python 3.13 virtual environment if needed and installs pinned dependencies. Python 3.13 with the Windows Python launcher must already be installed; obtain it from [python.org](https://www.python.org/downloads/) if missing. Open a fresh terminal after installation.

Manual commands, which also avoid PowerShell activation restrictions:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-visuals.txt
.\.venv\Scripts\python.exe src/dashboard.py --open
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765). Keep the terminal open. Ctrl+C stops the server. If port 8765 is occupied, use `python src/dashboard.py --port 8766 --open` with the venv Python path. Do not expose this local development server to the Internet.

No API key is required for routing, KG queries, airport facts, embedding proposals or saved evaluation results. Use the actual Python executable rather than changing system execution policy.

## 3 Reproduce the offline verification

Use another PowerShell window in the project folder:

```powershell
.\.venv\Scripts\python.exe src/run_everything.py --visuals
```

Expect exit code zero and an `OK` test summary. Inspect `Results/verification_summary.json`, `Results/test_results.txt`, `Results/sparql/verification.md`, `Results/phase2_embedding_results.md` and `Results/phase3_evaluation.md`. The current test count is recorded there; do not rely on an old screenshot's count after later changes.

The original snapshot has 38 airports, 60 runways, 153 segments, six aircraft types, 2,105 A-Box triples, 259 T-Box triples, 3,048 inferred triples and 45 blocked segments. The dispatcher benchmark is 12/12. All 16 queries must match; q09 has **12**, not the historical erroneous 30, rows. Exact GraphDB total counts can be larger because its inference engine adds axioms.

This command rebuilds from current CSVs, retrains models and writes current results. It does not reset CSVs with make_dataset.py, change submitted Word reports or make live API calls. Restart the dashboard after rebuilding so its in-memory graph/model matches disk.

## 4 Learn the five dashboard views

1. **Operations:** select KHI, DXB, B737-800; click Calculate feasible route. Expect KHI–UET–DXB, 1861.0 km. The direct leg is blocked by fictional RZ-ALPHA. Switch between Route and Network; zoom/reset the map. Try ISB–GIL with ATR72: no route because the scenario marks GIL closed. Try ISB–LHR with A320 to show the active-zone detour. Per-leg range assumes stops/refuelling; this is not continuous-flight fuel planning.
2. **Knowledge explorer:** choose CQ7 and Retrieve grounded answer. Expect 12 rows and a KG-only label offline. Expand executed SPARQL and evidence. Run q13 in SPARQL laboratory: false. Run q14: RZ-ALPHA explanation. Search the airport directory for ISB and inspect explicit and inferred facts.
3. **Hybrid reasoning:** choose ISB / ATR72 / five proposals. Generate hypotheses. Some proposals fail range/airspace, while DEL and ATQ pass the simplified checks for the shipped model. Passing does not create a route or establish that an airline operates the link. A retrained model can reorder candidates.
4. **Evaluation studio:** inspect all baselines. TransE is not the strongest model on this small graph. Offline Anthropic accuracy must say Pending, not 0% or 100%. Run real measurements only after section 5.
5. **Completion center:** read the task cards, download guides and check screenshot file presence. Checkboxes are stored only in this browser as personal reminders. They are not proof of completion.

## 5 Configure Anthropic safely

You must supply your own account access, API billing availability and model choice. I cannot create an API credential or fabricate calls for you.

1. Open the [Claude Console API keys page](https://platform.claude.com/settings/keys) and follow the [official key guide](https://platform.claude.com/docs/en/get-api-key).
2. Create an appropriate development key. Ensure API access/billing works for the selected account. Do not commit it, paste it into the project documents or include it in screenshots.
3. Choose an actual model ID available to that API account from the Console or official model documentation; do not copy an invented placeholder ID.
4. Stop the dashboard with Ctrl+C. In the same PowerShell window, enter the following. The key prompt is masked, and the key itself is not typed into a command line saved in history:

```powershell
$skyGraphSecret = Read-Host "Anthropic API key" -AsSecureString
$env:ANTHROPIC_API_KEY = [System.Net.NetworkCredential]::new("", $skyGraphSecret).Password
Remove-Variable skyGraphSecret
$env:LLM_MODEL = Read-Host "Available Anthropic model ID"
.\.venv\Scripts\python.exe src/dashboard.py --open
```

5. In Knowledge explorer, enable Use configured Anthropic model and retrieve CQ5. Check the model-call/validation details. An unavailable model, authentication failure, rate limit, truncated JSON or incorrect claims should produce an explicit failure/fallback, not an invented success.
6. A KG fallback is useful application behavior but is **not** a successful grounded LLM measurement. Inspect the raw model result and score separately.

The app reads environment variables from its own process. Setting them in another terminal does not update an already-running server. `.env.example` is documentation only; `.env` is not loaded automatically.

## 6 Run and discuss the actual paired experiment

From Evaluation studio click Run 20 Anthropic calls and confirm the displayed request count. Or use the configured terminal:

```powershell
.\.venv\Scripts\python.exe src/grounded_qa.py --compare --live
```

Keep the process running until ten pairs finish. This makes 20 API requests and may incur account usage charges. Each CQ is asked with the same model/settings, once without KG facts and once with retrieved evidence and executed SPARQL. The offline `prepared` directory does not count as measured results.

Open the new timestamped directory under `Results/llm_comparison/`. Preserve `comparison.json`, `comparison.md` and provenance examples. Check:

- All 20 call statuses are success before claiming a fully executed experiment. Failed calls have no model accuracy score and remain visible.
- Summary accuracy uses successful responses as its denominator; malformed answers from successful API responses count as incorrect. Cite the denominator, not just a percentage.
- Correctness means the full normalized tabular answer set matches the reference. Precision/recall and evidence coverage are separate. Generated explanations are not automatically certified.
- LLM-only may correctly abstain because the hazards and current snapshot are fictional and absent from its context. Discuss that limitation; do not generalize the outcome to all aviation knowledge.
- Compare actual paired answers: unsupported rows, missing rows, citation availability, equal performance and model failures. Quote only short relevant excerpts and refer to the full saved responses.

Capture `13_anthropic_comparison.png` or `.jpg` after a real run. Never expose keys. The offline rebuild preserves timestamped live runs. Refresh Evaluation studio to view the latest run.

## 7 Install and start GraphDB

1. Download GraphDB from the [official GraphDB product/download page](https://www.ontotext.com/products/graphdb/). Use a suitable available edition. Complete any vendor registration, licence acceptance or installation prompts yourself.
2. Follow the vendor instructions for that version and start GraphDB. Menu labels can differ by version; [official Workbench documentation](https://graphdb.ontotext.com/documentation/11.1/loading-data-using-the-workbench.html) explains imports.
3. Open [http://localhost:7200](http://localhost:7200). If your installation uses another port, use its actual address.
4. Create a **new** repository named `flightdispatch` using Setup → Repositories → Create repository (or the current equivalent).
5. Select **OWL2-RL (Optimized)** or the corresponding OWL 2 RL ruleset offered by your version. Keep the actual chosen ruleset visible in your notes. Select this repository in Workbench before imports or queries.
6. Save `05_graphdb_repository.png`: repository ID, selected repository and inference configuration must be legible.

Do not overwrite an unrelated repository or delete someone else's work. If redoing an experiment with changed data, create a new clearly named repository and adjust the endpoint rather than combining stale and fresh inferences.

## 8 Import the graph and run the rules

Choose **one** loading method.

**GUI method:**

1. Import → User data → Upload RDF files (wording varies).
2. Upload `Ontology/flight_dispatch_ontology.ttl` and `RDF_Knowledge_Graph/flight_dispatch_kg.ttl`.
3. Complete the import and check for parsing errors. Save `06_graphdb_import.png` with successful status and filenames.
4. Open `SPARQL_Queries/rules/run_all_rules.ru` in an editor; copy the entire file.
5. In the GraphDB SPARQL editor choose **Update**, paste the file, run it and wait for completion. The ordered R0–R6 numeric/application rules are required; OWL alone does not compare runway lengths or range.
6. Do not also import `inferred_facts.ttl` for this inference demonstration. Derive the application facts by executing the rules.

**CLI loading method, after manually creating an empty OWL2-RL repository:**

```powershell
.\.venv\Scripts\python.exe src/graphdb_verify.py --load
```

This uploads the two files, executes the actual Update rules and verifies the 16 queries. It refuses a repository already containing project instance data and never clears/deletes a repository. If your GraphDB requires authentication, use its GUI method; the helper does not store credentials.

After GUI loading, or for a repeat read-only check:

```powershell
.\.venv\Scripts\python.exe src/graphdb_verify.py
```

For another port/repository:

```powershell
.\.venv\Scripts\python.exe src/graphdb_verify.py --endpoint http://localhost:7200/repositories/your-repository
```

Actual successful endpoint results are saved under `Results/graphdb/` as CSVs plus JSON/Markdown verification. The helper is tested with a local contract fixture; an actual GraphDB run remains pending until your server is available. Local RDFLib results do not prove GraphDB execution.

**Fallback if no suitable inference ruleset is available:** create a separate repository with No inference and import schema, A-Box **and** `inferred_facts.ttl`. Queries can then run on pre-materialised facts. Label screenshots and report as “Python-materialised graph imported into GraphDB,” not “GraphDB inferred these facts.” Do not mix this claim with the preferred OWL/R0–R6 demonstration.

## 9 Execute and capture GraphDB queries

Run all `q01`–`q16` files and compare with `Results/sparql/verification.md` or the actual CSVs. Expected row counts for the unchanged snapshot:

| Query | Rows / ASK result |
|---|---|
| q01 | 10 |
| q02 | 37 |
| q03 | 32 |
| q04 | 23 |
| q05 | 21 |
| q06 | 5 |
| q07 | 14 |
| q08 | 37 |
| q09 | 12 |
| q10 | 18 |
| q11 | 2 |
| q12 | 6 |
| q13 | false |
| q14 | 1 |
| q15 | 32 |
| q16 | 5 |

For `07_graphdb_query_q09.png`, show the repository, real q09 text and the results count. If the whole result does not fit, keep exported CSV evidence too. The Python reference bug was fixed; **30 is not the correct q09 count**.

For `08_graphdb_inference.png`, run this actual query after rules:

```sparql
PREFIX fd: <https://krr.example.org/fd/ontology#>
PREFIX fdr: <https://krr.example.org/fd/data/>
SELECT ?cause WHERE {
  fdr:segment-OPKC-OMDB fd:blockedBy ?cause .
}
```

Expect `fdr:zone-RZ-ALPHA`. Explain the source facts (crossesZone, RestrictedZone and isActive true), R2, then the inferred blockedBy fact. This fact is not asserted in the original A-Box. SPARQL Update materialises a rule-derived fact; GraphDB may classify such inserted statements as explicit storage statements, which is distinct from their application-level derivation provenance.

For `09_graphdb_visual_graph.png`, use Explore → Visual Graph and search for `https://krr.example.org/fd/data/airport-OPIS`. Expand connectedTo, hasRunway and locatedIn. Capture the actual visible graph, not a substitute Matplotlib diagram.

## 10 Open and demonstrate Protégé

1. Download the desktop edition from [official Protégé software](https://protege.stanford.edu/software/). Follow the current [Windows installation guide](https://protegeproject.github.io/protege/installation/windows/) and complete any setup prompts yourself. Do not use the much older wiki's version number as the current release.
2. Extract/install as instructed. Launch the desktop application.
3. File → Open → `Ontology/flight_dispatch_ontology.ttl`. Confirm the ontology label and namespace `https://krr.example.org/fd/ontology#`.
4. In Entities / Classes, expand Airport, AircraftType and AirspaceZone. Show InternationalAirport/RegionalAirport/HubAirport, aircraft subclasses, and ProhibitedZone under RestrictedZone. Save `10_protege_hierarchy.png`.
5. In Object properties, select connectedTo and show Symmetric. Select hasRunway/runwayOf to show the inverse relationship, and inspect domain/range. Save `11_protege_properties.png`.
6. Run an installed reasoner via the Reasoner menu. Record the actual result. HermiT checks OWL semantics, not numeric SPARQL R0–R6 rules. If no reasoner is installed, follow the official plugin/version instructions or record that limitation. Do not invent a consistency pass.
7. To inspect individuals together with the ontology, use an ontology import/merge workflow supported by your version or create a separate combined file with `python src/prepare_protege.py` and open `Results/protege_combined.ttl`. This combines the schema and original instance facts; it does not inject Python-derived facts or replace your submitted schema.
8. Save `12_protege_reasoner.png` with the actual reasoner outcome and any warning. Check disjointness and restrictions. Distinguish the local custom integrity validator from a complete OWL reasoner.

## 11 Collect dashboard screenshots

Use Snipping Tool (`Win+Shift+S`) or browser capture. A desktop window around 1440 pixels wide makes tables and route explanations easier to read. Capture only actual current screens, without editing values into them.

- `01_dashboard_operations.png` or `.jpg`: default KHI–DXB dispatch, B737, UET route, distance and rejection explanation.
- `02_dashboard_knowledge.png` or `.jpg`: CQ7 with 12 rows and source label. Expand SPARQL if needed and preserve multiple captures if one screen cannot show it all.
- `03_dashboard_hybrid.png` or `.jpg`: ISB/ATR72 candidate cards, both pass/fail examples and rejection reasons.
- `04_dashboard_evaluation.png` or `.jpg`: actual embedding values/baselines and honest live comparison status.

Some dashboard screenshots may already exist from development QA. Inspect them and recapture if your final state differs. Save all captures under `Evidence/`, using the exact base names in `Evidence/README.md`. The Completion center reports presence only; manually check readability and meaning.

## 12 Review source data findings

Read `Results/source_audit.md` and `.json`. They compare every airport and runway designator against pinned OurAirports data and aircraft references against OpenAP. Provider URLs, commit IDs, download times and hashes make the audit reproducible:

```powershell
.\.venv\Scripts\python.exe src/source_audit.py
```

The source cache is ignored by Git. `--offline` works only after the snapshots were downloaded locally. `--refresh` requests a newer provider snapshot; keep separate evidence if comparing dates.

The audit finds material differences from the curated submission. OurAirports is community-maintained, not an aeronautical authority; OpenAP model range is not a certified dispatch limit. The project's weather/closures/routes are fictional/curated and aircraft runway minima are simplified assumptions. Report them honestly. Do not silently copy provider data into the submitted scenario or treat unchanged outputs as results from a corrected dataset.

If the instructor specifically requires replacing the curated scenario with provider values, make that a separate dataset version/branch, retain provenance, rebuild all artifacts and recapture screenshots. Performance numbers, suitability and route answers may change. No manually edited metric or screenshot can substitute for the rerun.

## 13 Confirm real contributions

Each member should write a short statement of work actually performed, files inspected/changed, commands run, problems resolved and what they can explain. Do not assign an implementation to someone merely because their name appears on a commit. Use `TEAM_WORKFLOW.md` for isolated genuine review branches. Have each person create their own review notes/commits with their own identity.

The course brief permits AI as a learning aid but requires understanding and acknowledgement. Add a truthful acknowledgement of AI-assisted implementation and public resources, and ensure everyone can modify/defend the code during viva.

## 14 Rehearse the live demo

Use `DEMO_AND_VIVA.md`. Rehearse with Internet unavailable first: the local dashboard, routing, graph queries and saved embeddings should work. Then rehearse the actual Anthropic path with working credentials. Keep a saved successful live run as evidence in case the API is unavailable during the viva, and label it recorded rather than live.

Have GraphDB and Protégé open before the presentation, with the correct repository/schema selected. Keep commands, source files, three inference proofs and the complete result artifacts available. Do not show credentials on a projector.

## 15 Final report and final verification

After real external evidence is collected, rerun offline verification, check the actual live run and rebuild current reports. The generated implementation report explicitly distinguishes pending and measured evidence. Preserve original Iteration 1 reports separately.

```powershell
.\.venv\Scripts\python.exe src/run_everything.py --visuals
.\.venv\Scripts\python.exe src/build_iteration2_report.py
.\.venv\Scripts\python.exe src/submission_check.py
```

`submission_check.py` checks required artifact presence, latest successful local verification, actual live-run completeness and evidence-file presence; it cannot certify personal understanding or screenshot authenticity. It reports missing items and never manufactures them. Any remaining pending state must be disclosed in your report.

## 16 Commit and publish the branch

Local checkpoint commits already exist. Review the working tree and actual changes before publishing:

```powershell
git status
git log --oneline -6
git diff
git push -u origin codex/iteration-2
```

Pushing publishes the branch, not a merge into main. Open a PR if your team uses review. Wait for GitHub Actions to finish and inspect its actual status; a configured workflow is not evidence that remote CI ran. Resolve failures before merging. Each partner should review real changes, not empty commits for appearance.

## 17 Build and inspect the submission package

```powershell
.\.venv\Scripts\python.exe src/package_submission.py
```

The package is written to `outputs/SkyGraph_Iteration2.zip` inside the repository (the outputs directory is ignored). It includes source, pinned requirements, dashboard assets, data/schema/graphs, queries, results, reports, guides and actual evidence. It excludes .git, .venv, caches, secrets and prior ZIP files. A manifest records file hashes and archive integrity. Do not submit a virtual environment or API key.

Extract the ZIP into a new folder. Install requirements there, run the test suite and start the dashboard. Check that file links, map assets, the model and evidence exist. Ensure the final report matches the packaged results, not an older ZIP.

## 18 Upload and final personal checklist

You must perform the course upload and viva yourself:

- Confirm the latest instructor deadline, naming convention and requested format; the Iteration 2 brief specifies Sunday 29 November 2026 at 11:55 PM Pakistan time.
- Check all three members' names/IDs and actual contribution statements.
- Include final source/data/ontology/queries/results, modern KG outputs, real model experiment, current report and screenshots.
- Upload ONLY the consolidated project report PDF to Classroom. Keep all code and relevant artifacts on GitHub. Open the uploaded PDF and verify its links and pages. Do not upload the ZIP or video to Classroom.
- Keep a local backup and recorded successful outputs. Be ready to demonstrate code and answer viva questions.

## Troubleshooting

| Symptom | Action |
|---|---|
| py or python not found | Install Python 3.13 with the launcher; reopen terminal. Use the exact venv path after creation. |
| Activation script blocked | Do not change execution policy; call `.venv\Scripts\python.exe` directly. |
| Dashboard connection error | Start the server, use its printed localhost URL, keep terminal open; check port conflicts. |
| Snapshot/model stale | Rerun rebuild after CSV changes, then restart the server. Never bypass model fingerprint checks. |
| Map missing | Extract the whole package, including Dashboard/assets/world.geojson; do not open index.html directly. |
| Anthropic unavailable | Set both variables in the server terminal; verify model/API account access; restart. Inspect safe call status for HTTP401/403/429 or other failures. |
| GraphDB endpoint unreachable | Start GraphDB and verify port/repository ID; use GUI login if authentication is enabled. |
| Inference queries empty | Confirm correct repository, OWL ruleset, both imports and complete numeric Update execution. |
| GraphDB q09 differs | Use current query/data; compare the exported CSV; check for stale mixed datasets or duplicate/old derivations. |
| Protégé reasoner fails | Save actual warning, verify installed reasoner/version and ontology loading; do not relabel a failure as consistency. |
| Evidence marked missing | Use exact filenames/extensions under Evidence/ and refresh file detection. |
| Live calls interrupted | Keep the partial timestamped run; fix configuration and create a new complete run. Do not copy prepared answers into it. |

Official references were checked on 28 November 2026. Product UI labels may vary; the exact project filenames, commands, source labels and evidence expectations above are the stable parts of this workflow.
