# Iteration 2 progress

Updated: 28 November 2026 (Asia/Karachi).

## Scope and source review

User request: review the existing idea, all project documents and submitted Iteration 1, implement the suitable Iteration 2 work, and maintain this log. Document instructions are project requirements and historical plans, not authorization to publish, submit, or assign contributions.

Baseline: `Abdul-Samad-17/SkyGraph-Flight-Dispatch-KRR`, main commit `84214ad`; implementation branch `codex/iteration-2`. Local checkout: `SkyGraph/` in the task workspace. Original supplied documents and archives remain untouched.

Reviewed: course brief `KRR_Project_Fall_2026.docx`, Iteration 1 work file, both report documents in `files.zip`, both nested submission archives, repository README, master handbook, ontology, datasets/provenance, SPARQL/rules, source modules, stored results and guides. Detailed comparison and executable checks are in progress.

The brief defines M4 (modern KG reasoning) and M5 (grounded LLM application and comparison). The repository calls these Phase 2 and Phase 3. This implementation covers the post-Iteration-1 work together, with separate results. Industrial extensions in the handbook (ETOPS, live aviation feeds, 4D trajectories, GNNs) remain future work: the current curated dataset cannot substantiate them.

## Completed

- [x] Cloned current repository and created an isolated implementation branch.
- [x] Extracted supplied documents and nested archives for read-only comparison.
- [x] Identified existing TransE, routing and copilot prototypes; preserve and improve them.
- [x] Identified full-network HubAirport feature leakage in embedding training.
- [x] Identified incomplete actual SPARQL verification and missing real paired LLM experiment.

## Implementation and verification remaining

- [x] Record baseline tests and compare archives with GitHub.
- [x] Execute all SPARQL queries and rules with a standards-based engine; reconcile expected outputs.
- [x] Implement leakage-controlled train/validation/test embeddings, typed negative sampling, baselines, saved model and reproducible evaluation.
- [x] Separate held-out edge recovery from genuinely new candidate links; retain symbolic rejection evidence.
- [x] Make symbolic checks use current dataset geometry rather than generator constants.
- [x] Strengthen copilot grounding and failure handling; make LLM configuration explicit.
- [x] Implement the 10-CQ paired experiment with honest pending/error statuses and auditable responses.
- [x] Add meaningful regression tests and run the complete verification workflow.
- [x] Provide setup requirements, commands, implementation report, limitations, demo and final result artifacts.

## External evidence still needed

- Real LLM comparison requires a configured model/API or locally running model. No API results will be invented or labelled completed without execution.
- GraphDB/Protege GUI screenshots and team viva/contribution confirmation require actual team evidence; local SPARQL verification does not establish those GUI actions.
- Curated airport/aircraft values and fictional hazards remain an academic dataset. Historical numerical results are baseline results, not evidence for the revised pipeline.

## Work log

- 28 November: initial audit and scope recorded; implementation started.
- 28 November, implementation checkpoint: all 16 SPARQL files pass on both Python materialisation and independently executed OWL-RL/SPARQL rules. Fixed q09 reference results from 30 to 12 valid paths. New TransE mean test MRR 0.346 across seeds 7/17/27; popularity 0.503, random 0.200. Rules rejected 692/1128 novel proposals (61.35%). No claim that TransE beats the strongest baseline.
- 28 November, integration checkpoint: added actual SPARQL retrieval for ten distinct CQs, strict tabular answer/citation checking, paired Anthropic experiment with checkpoints, three recursive provenance examples, explicit API failures, offline/live artifact separation and model fingerprint checks. User selected Anthropic; no credentials or model are configured. Regression suite and full rebuild are underway.
- 28 November, verification checkpoint: complete rebuild with maps and experiment figures passed. All 44 tests pass; all 16 actual queries and eight rule-output checks match; deterministic dispatcher benchmark passes 12/12. Unified CLI smoke checks pass for dispatch, formal CQ7 and novel-link predictions. Compile checks, dependency integrity and git diff whitespace checks pass. Charts were visually inspected. Last-run evidence is in Results/verification_summary.json and Results/test_results.txt.
- 28 November, delivery checkpoint: source review, requirements mapping, current README, generated implementation report, model/results, three provenance examples, offline Anthropic experiment preparation and CI configuration are complete. Code remains local on codex/iteration-2 with uncommitted reviewable changes; no push or submission was made. The original Word/PDF/LaTeX submission files are preserved. A portable source/results package is prepared from repository files, excluding .git, virtual environments, caches and credentials.
- 28 November, version-control follow-up: user requested periodic commits. Record completed implementation and documentation as separate local checkpoints under the configured Huzaifa Mudassar identity. Continue committing logical verified changes during future work; no background commit scheduler is installed. Added TEAM_WORKFLOW.md for genuine partner reviews on isolated branches and distinct files. No partner authorship or contribution is fabricated. No remote push is part of this checkpoint.
- Local implementation checkpoint committed as `9e3d73c` (reasoning, grounded QA, tests and measured outputs). Documentation and genuine partner-review guidance form the following checkpoint. Original verification remains 44 passing tests; the follow-up generator change only removes an extra Markdown trailing blank line.

## Current outcome and next actions

### Expanded dashboard and completion work requested 28 November

- [x] Implement local Python dashboard API for routing, actual SPARQL/CQ retrieval, airport facts, model proposals, results and evidence readiness.
- [x] Implement responsive visual dashboard with Operations, Knowledge explorer, Hybrid reasoning, Evaluation studio and Completion center.
- [x] Perform browser checks of real route, CQ7 and embedding proposals; keep live API results explicitly pending.
- [x] Audit all 38 airports, 60 local runway designators and six aircraft references against pinned public-provider snapshots, with source hashes and disclosed assumptions. Dataset stays the submitted curated scenario; provider differences are review findings, not silent replacements.
- [ ] Finish dashboard API/security regression checks and final desktop/mobile visual QA.
- [ ] Add a complete step-by-step GraphDB, Protege, Anthropic, screenshot, contribution and submission guide.
- [ ] Add demo/viva playbook, GraphDB verification helper and final artifact packaging.
- [ ] Refresh report with dashboard/source-audit evidence, run complete verification and create final commits.

Implementation and offline verification are complete. The post-Iteration-1 work is ready to review and reproduce. These external completion items remain open:

- [ ] Set ANTHROPIC_API_KEY and LLM_MODEL, then run `python src/grounded_qa.py --compare --live` for 20 actual model calls. Inspect the timestamped raw responses and write the discussion from measured results; prepared artifacts deliberately contain null accuracy.
- [ ] Capture real GraphDB/Protege evidence if required, and confirm authoritative source values before representing the dataset as verified aviation data.
- [ ] Confirm actual individual contributions, acknowledge AI-assisted work under the course brief, and prepare the live demo/viva.

Current report: [Report/ITERATION_2_IMPLEMENTATION.md](Report/ITERATION_2_IMPLEMENTATION.md). Setup/demo: [README.md](README.md). Detailed source findings: [REVIEW_AND_REQUIREMENTS.md](REVIEW_AND_REQUIREMENTS.md). No real LLM performance, grade or submission acceptance is asserted.


## Finalisation checkpoint: actual tools and consolidated submission

- [x] Actual GraphDB 11.5.1 flightdispatch repository created with OWL2-RL Optimized; schema and ABox imported; custom Update added 1,052 statements. All 16 real endpoint queries pass; CSVs and JSON saved.
- [x] Actual Protégé 5.6.9 + HermiT classification completed; hierarchy/property/reasoner evidence captured. GraphDB and dashboard screenshots captured. Only screenshot 13 depends on the actual Anthropic run.
- [x] Full offline core rebuild and 62 tests pass; existing trained model remains current. Added unseen entity-neighbourhood SPARQL QA with bounded context and explicitly unverified model interpretation.
- [x] Added consolidated PDF builder covering both iterations, 15 CQs/mapping, research citations, eight complete query listings/outputs, actual tool screenshots and ten actual-or-pending comparison pairs.
- [x] Added PDF-only submission guide, 3–5 minute recording script, metadata and conservative readiness checks. Instructor account is mehreenjavaid75-collab. Deadline: 29 November 2026, 23:55 PKT.
- [ ] Configure Anthropic and run/review twenty actual responses; capture Evidence/13_anthropic_comparison.jpg; review CQ4/CQ5/CQ10 generated explanations and paired discussion.
- [ ] Owner sends instructor collaborator invitation; enter actual external demo URL/duration, confirm genuine team contributions and provide Shaheed's username when available.
- [ ] Commit final human-completed metadata/results, regenerate PDF against that source hash, check links/access, and upload ONLY the PDF. Do not submit the backup ZIP to Classroom.

Publication checkpoint: the implementation branch `codex/iteration-2` was successfully pushed to origin on 28 November 2026. Main was not merged. Screenshot viewport capture was corrected for GraphDB 07/08 to retain visible results; complete endpoint CSVs remain the primary query evidence. The consolidated PDF remains a review copy pending the six external readiness items.


## 29 November live demo update

The instructor update supersedes mandatory video: live laptop execution is required; video is optional contingency evidence.

- [x] Added actual CSV-to-original-RDF tracing, graph-size check (2,105 instance triples), three explicit/inferred proof examples, live preflight and runtime edited-query execution.
- [x] Added a practice SELECT and regression checks proving a threshold change changes actual result rows; sixteen original benchmark query files remain available.
- [x] Expanded report generator with an editable Word export and twenty numbered screenshot spaces; Word rendering inspected. Added current run/capture instructions and a TBox/ABox conceptual reference.
- [x] Full offline rebuild and 65 tests passed. Real Anthropic experiment remains pending credentials; no synthetic model scores substituted.
- [x] Verified GitHub links the existing commit authorship to Huzaifa1102. Continue genuine commits under that identity; default-branch contribution displays may require owner merge.
- [ ] Start/rehearse GraphDB, Protege and the configured model live; capture new evidence; complete all ten actual A/B answers and discuss a real error/limitation.
- [ ] Fill real contribution confirmations, invitation status and Shaheed username; insert screenshots into the Word report, review every page and export DELIVERABLES/FINAL_REPORT.pdf. Only that PDF is uploaded.


## Free tier LLM integration requested 29 November

- [x] Added Gemini generateContent and Groq chat-completions adapters, preserving legacy Anthropic and keeping all credentials server-side. Explicit provider selection never falls back to a paid provider after an error.
- [x] Added public provider/model status, account model listing, safe quota/transport statuses and per-process pacing (Gemini 13 s; Groq 3 s by default).
- [x] Added resumable ten-CQ comparisons: reuse saved successful calls only with the same provider/model/dataset/prompts, pause on transport/quota errors, and reject mixed returned model versions as a complete same-model experiment.
- [x] Added free-tier launcher, FREE_LLM_SETUP.md, provider-neutral UI/report wording and free-tier setup in the delivery instructions. Official pricing/API sources were checked; account-specific free quotas must still be confirmed by the user.
- [x] Eight provider/resume contract tests pass with fake HTTP responses; the existing seventeen Iteration 2 regression tests also pass. These fixtures are not measured live model outputs.
- [ ] Create a personal free-tier Gemini or Groq key, select an account-available model, run the real experiment and review actual answers. No user key was available during implementation.

Free-provider final verification: full offline rebuild and all 73 tests passed. Browser controls show generic language-model setup and free-provider instructions. No actual model calls were made without user credentials.
