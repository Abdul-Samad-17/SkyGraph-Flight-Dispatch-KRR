# Live demo and report completion steps

The 29 November update requires live execution on the configured laptop. Screenshots and recordings do not replace it. Video is OPTIONAL contingency material. Earlier mandatory-video advice is superseded. Submit only the completed consolidated PDF to Classroom, with source/artifacts on GitHub. Original deadline: 29 November 2026, 11:55 PM PKT, unless separately changed by the instructor.

## 1 Open the project terminal

```powershell
Set-Location 'C:\Users\Hp\OneDrive\Documents\ChatGPT\KRR_Iteration_2\SkyGraph'
.\.venv\Scripts\python.exe src/live_demo.py preflight
```

Preflight reports graph size, query count, three proofs, model freshness, GraphDB availability, API configuration and matching comparison completeness. Configuration presence does not prove a successful API call.

## 2 Configure a free-tier Gemini or Groq model

Follow FREE_LLM_SETUP.md. Gemini is recommended; Groq is an alternative. Both require your own free-tier API key and have account quotas. The application never enables billing or switches providers after a failure.

```powershell
$env:LLM_PROVIDER = 'gemini'
$skyGraphSecret = Read-Host 'Gemini API key' -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', $skyGraphSecret).Password
Remove-Variable skyGraphSecret
$env:LLM_MODEL = 'gemini-3.5-flash-lite'
$env:LLM_REQUEST_INTERVAL = '13'
.\.venv\Scripts\python.exe src/grounded_qa.py --compare --live
```

Confirm this model is available on your account's Free tier. A new experiment needs twenty requests and takes several minutes with pacing. If quota/network interrupts it, use the printed --resume command with the same provider/model/dataset. Successful responses are reused. Review all ten actual pairs, unsupported answers and CQ4/CQ5/CQ10 explanations in the timestamped run. Prepared data/API errors are not model answers. Do not claim improvement without measured support.

Commit real results, then generate the Word template BEFORE inserting screenshots:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-report.txt
.\.venv\Scripts\python.exe src/build_final_report.py --screenshot-placeholders --docx
```

This produces an EMPTY screenshot template under outputs. Back up edited Word files before regenerating. The delivered template honestly marks the experiment pending. If generating after delivery, copy the new DOCX to DELIVERABLES/01_REPORT_EDITABLE.docx.

## 3 Start GraphDB

Start GraphDB Desktop. Wait for http://127.0.0.1:7200 and select flightdispatch. Do not modify unrelated repositories. The repository was verified on 28 November; it must be running for the live demo.

If missing on this laptop: create flightdispatch with OWL2-RL Optimized; import Ontology/flight_dispatch_ontology.ttl and RDF_Knowledge_Graph/flight_dispatch_kg.ttl; run the complete SPARQL_Queries/rules/run_all_rules.ru. Do not mix the separately materialised Python graph into it without understanding duplicate reasoning.

```powershell
.\.venv\Scripts\python.exe src/graphdb_verify.py
```

All sixteen endpoint queries should pass. This reads without resetting the repository. In the workbench run `SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }`. Explain that inferred-store counts differ from the original 2,105 ABox triples.

## 4 Open Protégé

Open Results/protege_combined.ttl. Show Entities > Classes, Object properties and a named airport individual. Select networkReachable for symmetry/transitivity, and hasRunway/runwayOf for inverse properties. Start HermiT and show actual completion or the actual error. Yesterday's screenshot is not proof of today's run. Keep the conceptual design reference beside you.

## 5 Trace source data and run reasoning

```powershell
.\.venv\Scripts\python.exe src/live_demo.py trace --airport OPIS
.\.venv\Scripts\python.exe src/reasoner.py
.\.venv\Scripts\python.exe src/live_demo.py proofs --compact
```

Trace output shows the actual CSV row, runway rows, ETL filename, RDF URI/stored triples and original count. Point to latitude 33.5607, longitude 72.8516 and the 3,658 m runway. Proof output shows suitability, blocked segment and diversion. For EACH show a stored premise, rule ID and newly inferred conclusion. These conclusions are absent from the original ABox.

## 6 Run queries and practise changing one

```powershell
.\.venv\Scripts\python.exe src/live_demo.py query --id q01
.\.venv\Scripts\python.exe src/live_demo.py query --id q05
.\.venv\Scripts\python.exe src/live_demo.py query --id q09
.\.venv\Scripts\python.exe src/live_demo.py query --id q14
Copy-Item SPARQL_Queries/runtime_practice.rq.example outputs/runtime_practice.rq
.\.venv\Scripts\python.exe src/live_demo.py query --file outputs/runtime_practice.rq
```

Open outputs/runtime_practice.rq in an editor. Change `FILTER (?length > 3500)` to `> 4000`, save and rerun the last command. Explain changed rows. Keep the sixteen benchmark queries unchanged. You can also paste the edited SELECT into GraphDB and Run. The local runner permits SELECT/ASK and rejects remote SERVICE/FROM; rule updates belong in the project workbench.

## 7 Start the dashboard in the SAME configured terminal

```powershell
.\.venv\Scripts\python.exe src/dashboard.py --open
```

Keep that terminal running. Open http://127.0.0.1:8765. A separately double-clicked launcher may not inherit API variables.

- Operations: KHI to DXB, Boeing 737-800, Calculate. Explain KHI-UET-DXB and RZ-ALPHA blocking the direct leg.
- Knowledge explorer: run CQ7; expand actual query/evidence and show 12 rows.
- Hybrid reasoning: ISB, ATR72, Generate. Explain one rejected and one feasible hypothesis; neither becomes an actual route.
- Evaluation studio: refresh measured baselines/model results. Keep the run JSON/Markdown open for ALL ten full A/B answers; the dashboard summary alone is not the complete table.

## 8 Answer the instructor and show insufficient evidence

In Knowledge explorer use Or ask an unseen question, enable the configured model, and enter the instructor's actual question. Show retrieved rows, SPARQL, generated response and evidence IDs. Retrieval resolves supported airport/aircraft entities; explain unsupported question types honestly.

For insufficient evidence ask `What is the live fuel price for an A320 at Islamabad?`. The graph has no live price. The model should abstain; if it invents a value, record an error. Also try a completely unknown airport for deterministic abstention without a model call. Missing evidence is not proof of real-world absence.

## 9 Capture and insert the twenty report figures

Use Win+Shift+S and save readable PNG/JPG images. Keep relevant queries/results together and hide keys/notifications. Existing captures 01–12 may be reused if accurate, but cannot replace live execution. Save new captures under DELIVERABLES/SCREENSHOTS_READY or Evidence/ using these basenames.

In Word Find the SLOT number, click inside its bordered box, delete placeholder text, Insert > Pictures > This Device. Use In Line with Text, preserve aspect ratio, and approximately 6.2 inches width. Keep the caption below. Use multiple images for long output rather than unreadable shrinking.

| Word slot | Capture or insert | Basename and visible content |
|---|---|---|
| 01 | Generated KG overview | Visualization/kg_network_overview.png |
| 02 | CSV to graph | 14_source_to_graph.png: CSV/runway row, exact URI/triples, count 2105 |
| 03 | Three inference proofs | 15_three_inferred_facts.png: three conclusions, rule IDs and explicit premises; multiple images allowed |
| 04 | Unseen-question rehearsal | 16_unseen_question.png: practice question, actual answer and evidence |
| 05 | Insufficient evidence | 17_insufficient_evidence.png: unavailable question and actual abstention |
| 06 | Runtime query change | 18_runtime_query_change.png: threshold and changed rows |
| 07 | GitHub and revision | 19_github_revision.png: branch, README/setup and submitted hash |
| 08 | Operations | 01_dashboard_operations.jpg: route and blocker |
| 09 | Formal CQ | 02_dashboard_knowledge.jpg: CQ7 and 12 rows |
| 10 | Hybrid proposals | 03_dashboard_hybrid.jpg: accepted/rejected hypotheses |
| 11 | Evaluation | 04_dashboard_evaluation.jpg: actual protocol, baselines and model status |
| 12 | GraphDB setup | 05_graphdb_repository.jpg: flightdispatch and ruleset |
| 13 | GraphDB imports | 06_graphdb_import.jpg: schema/ABox success |
| 14 | GraphDB multi-hop | 07_graphdb_query_q09.jpg: q09 and 12 result count |
| 15 | Visual graph | 09_graphdb_visual_graph.jpg: actual OPIS neighbourhood |
| 16 | GraphDB inference | 08_graphdb_inference.jpg: derived RZ-ALPHA blocker |
| 17 | Protégé hierarchy | 10_protege_hierarchy.png: classes |
| 18 | Protégé property | 11_protege_properties.png: selected characteristics |
| 19 | Protégé reasoner | 12_protege_reasoner.png: actual state/inferred facts |
| 20 | Paired experiment | 13_anthropic_comparison.jpg: all ten actual CQ outcomes; multiple images allowed |

For the report, use a rehearsal question you actually ran and label it as a rehearsal. Do not claim the instructor selected it. The instructor will select a fresh question during the live demo.

Slots follow report order: SLOT 02 uses filename 14, not filename 02. All slots are blank in the editable template even when an older capture exists.

## 10 Complete the report text

Remove review/pending wording only after its evidence is complete. Confirm names, IDs, usernames and representative real commit URLs. Include the actual practice unseen question/answer/context, insufficient-evidence outcome and one error/limitation. Ten-CQ answers must be actual A/B responses and correctness, not preparation data. The builder incorporates matching timestamped runs. Keep raw responses on GitHub.

Retain the embedding limitation: TransE MRR 0.346 versus popularity 0.503. Discuss three model explanations separately from symbolic proofs. Keep research citations/references and verify the source revision link.

## 11 Contributions and instructor access

Commits use Huzaifa Mudassar and the Huzaifa1102 noreply address. Branch history shows genuine commits immediately. GitHub's profile calendar generally counts commits after they reach the default branch; ask the owner to review/merge if appropriate. Do not create empty or falsely attributed partner commits.

Owner Abdul-Samad-17 must invite mehreenjavaid75-collab through Settings > Collaborators > Add people. This remains a manual owner action. Set instructor_invitation_sent true in Report/submission_metadata.json only after confirmation. Shaheed's username stays pending. Each member confirms real work in Report/TEAM_CONTRIBUTIONS.md with files and commit links and rehearses their component.

## 12 Commit, export and submit

Commit actual source/results/metadata before generating the report. Its cover records that source revision. Later screenshot/report-only commits do not change the described code. Review staged files and exclude secrets.

```powershell
git status
git add Results Report Evidence
git commit -m 'docs: add actual model results and team-reviewed demo evidence'
git push origin codex/iteration-2
git rev-parse HEAD
```

Do not create an empty commit if nothing changed. In Word save a completed DOCX, check its source hash, then File > Export > Create PDF/XPS. Inspect EVERY PDF page for blank boxes, cropped images, missing answers and pending metadata. Open GitHub links. Save it as DELIVERABLES/FINAL_REPORT.pdf. Set final_report_reviewed and live_demo_rehearsed true in Report/submission_metadata.json only after personally completing both checks, then rerun src/submission_check.py. Upload ONLY the completed PDF to Classroom; Word/reference/code ZIP are supporting materials.

Bring laptop/power, installed tools, internet/model access, sixteen queries, conceptual reference and actual results. Start tools before your slot and rehearse a modified query plus a partner-selected unseen question. Video is optional backup.

GitHub contribution visibility reference: https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/troubleshooting-missing-contributions (checked 29 November 2026).
