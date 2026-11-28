# Source review and Iteration 2 requirements

Review date: 28 November 2026. Repository baseline: `84214ad` on `main`.

## What the supplied material establishes

| Source | Finding and consequence |
|---|---|
| KRR_Project_Fall_2026.docx | Full course brief: M1–M3 are the knowledge foundation; M4 requires one modern KG reasoning option; M5 requires a grounded LLM application and ten-CQ LLM-only comparison. |
| AI3001_Iteration_1_Work_File.docx | Iteration 1 foundation and submission requirements; the existing domain must be continued. It is not an Iteration 2 work file. |
| files.zip / AI3001_Iteration1_TeamName.zip | Submitted-style foundation package. Its source already includes prototype embeddings, copilot and evaluation modules even though its report describes them as later work. |
| files.zip / AI3001_Final_Project_Complete.zip | Contains the same core prototype source as the GitHub baseline. The label “Complete” does not establish completion of real LLM experiments or GUI verification. |
| files.zip / both standalone Word reports | Iteration 1 plans and full prototype description; team placeholders appear in these versions. The full report explicitly says the LLM baseline was not run. |
| GitHub Word reports, seven-page KRR_Project.pdf, Iteration 1 LaTeX | Later team details and historical presentation of Iteration 1. Preserve submitted versions. Some claims and numbers conflict with executable data; use current result artifacts for Iteration 2. |
| README, PROJECT_DOCUMENTATION.md, GRAPHDB_GUIDE.md, PROTEGE_GUIDE.md | Existing architecture, executable commands and future expansion catalog. A guide is not evidence of an action performed in GraphDB or Protege. |
| Dataset/SOURCES.md and all eight CSVs | Curated airport/aircraft/network values, fictional zones/hazards/scenarios. No claim of machine-downloaded or live aviation data is supported. |
| Ontology, RDF graphs, 16 queries, Update rules, all Python modules and stored results | A working foundation and prototypes, with the correctness and evaluation gaps below. |

Archive comparison against GitHub HEAD: the final ZIP has 54 byte-identical files and 25 files differing only in line endings. Its substantive differences are README, the two Word reports and build_report.py (team/report edits). The Iteration 1 ZIP has 50 byte-identical files, 25 line-ending-only differences and substantive changes in README, its Word report and build_report.py. Core reasoning, embedding, routing, copilot, ontology and dataset content are shared. The untouched original final-package tests pass 27/27 using the new environment.

Archive SHA-256:

- AI3001_Final_Project_Complete.zip: `a71bfd70907ddbd7ff73e83ed3b551a210932b066f89a1b2926b1f3ac158636b`
- AI3001_Iteration1_TeamName.zip: `ad845560ed222c6c6202442a99520683a8cd3abdac1895c7ab0bd991cc0f7e4b`

## Findings resolved in this implementation

1. **Incorrect q09 Python reference.** Checking that a second segment contained Dubai and the intermediate airport admitted arbitrary Dubai segments when the intermediate was Dubai itself. Exact endpoint-set checking changes 30 reference rows to 12. Actual SPARQL confirms 12 on both materialisation paths. The query file itself was correct.
2. **Topology leakage into embeddings.** Full-network HubAirport labels were fed as training side facts before held-out-edge evaluation. Removed topology-derived features, introduced validation selection, and recorded all splits.
3. **Untyped and false-positive negative corruptions.** The prototype sampled airports as tails for country/type relations and did not reject known training facts. New sampling respects observed relation types, excludes training positives and connectivity self-links. Held-out positives remain unknown and can be sampled as negatives; no test-set oracle is used during fitting.
4. **Single split and weak reporting.** Added three fixed seeds, a predefined four-configuration validation grid, mean/std test results, common-neighbor baseline, connectivity-only ablation and loss curves. TransE does not beat popularity here.
5. **Held-out recovery confused with novelty.** New proposals exclude every known network edge, including validation/test edges. Recovery and novel proposals are separate modes. Feasible novel hypotheses never become routing facts.
6. **Hard-coded “independent” source data.** The verifier and candidate geometry now read the actual CSV files. It remains independent of RDF/rule code but shares the geometry helper, so it is not an independent geometry implementation. CSV validation rejects invalid endpoints, coordinates, flags, references and duplicate links before ETL.
7. **SPARQL verification was originally lint and Python outputs.** Actual RDFLib queries, actual SPARQL Update execution with OWL-RL, row-multiset comparison, rule parity and Update idempotence now have saved evidence.
8. **Displayed SPARQL was described as executed.** The legacy routing CLI now labels it an equivalent template. The formal-CQ application really executes the query before calling the model.
9. **Misleading tests and permissive guard.** Removed unconditional success expressions and tested missing-aircraft clarification, unknown airport routes, negation bypasses, CSV drift, leakage, model serialization, malformed model responses and failed experiment calls.
10. **Unusable guessed LLM model and silent failures.** Anthropic now requires an explicit LLM_MODEL and key. Request status, model, usage, truncation indicator and safe error categories are retained. Offline answers are labelled KG-only.
11. **Missing paired experiment.** Added ten distinct submitted CQs, identical answer schema/model settings, full raw responses and prompts, factual row precision/recall, exact result-set correctness, citation checks and partial-run checkpoints. No synthetic model measurements are substituted.
12. **Incomplete provenance.** Added runway ownership, scenario-distance links and full hub aggregation premises to derivation records. Three recursive examples separate explicit facts, inferred facts and generated text.
13. **Destructive rebuild behavior.** Rebuilding no longer resets edited CSVs from make_dataset.py or regenerates submitted Word reports. Live LLM outputs are separated from offline preparation and each live run gets a new directory.

## Course requirement mapping

| Requirement | Implementation/evidence | Current status |
|---|---|---|
| Continue selected domain and Iteration 1 | Existing ontology, CQs, curated dataset and routing preserved | Done |
| Modern KG reasoning, Option D | src/embeddings.py; Results/phase2_embedding_results.json and .md; Results/models/transe.npz | Implemented and executed |
| Meaningful hidden-link recovery | Undirected disjoint splits, validation-only selection, filtered test ranking | Executed |
| Symbolic plus embedding reasoning | Novel-link ranking, feasibility checking, rejection causes, accepted hypotheses | Executed |
| Natural-language application | src/app.py; copilot for free-form dispatch; grounded_qa for catalog CQs | Offline application verified |
| Retrieved context to LLM | Actual SPARQL result packets to Anthropic; complete tabular claim/citation checks | Implemented; real API run pending configuration |
| Ten-CQ LLM-only vs grounded comparison | Results/llm_comparison/prepared/; --compare --live | Prepared; no measured LLM outcomes yet |
| Three explanation paths | Results/llm_comparison/prepared/provenance_examples.json and .md | Executed |
| Source code, data, ontology, queries/results, visualizations | Repository and portable package | Present |
| Updated implementation report | Report/ITERATION_2_IMPLEMENTATION.md | Generated from current results |
| Contributions, screenshots, live viva | Team confirmation and real GUI evidence | Still team work |

## Historical claims requiring care

- The handbook describes 72 PositionDistance nodes; the current RDF contains 94, as recomputed in graph_statistics.md.
- The LaTeX narrative says a roughly 6053 km ISB–LHR leg violates A320 range while quoting a larger limit. The current aircraft CSV says 6150 km; the reroute is explained by the active zone, not that range comparison.
- Stored reports/handbook quote different embedding rejection percentages and single-seed scores. They describe historical builds and are not the revised protocol's measurements.
- Local OWL-RL/SPARQL execution establishes engine parity for this snapshot. It does not establish a GraphDB GUI import, HermiT consistency check, or full OWL 2 RL conformance of the small custom Python reasoner. Closed-world dispatch rules and integrity checks are separate from OWL open-world semantics.
- The free-text routing guard remains heuristic and can miss paraphrased unsupported claims. Use the formal-CQ path when strict, complete tabular grounding is required. It does not display arbitrary generated explanations as verified facts.

## Scope decisions

The feasible implementation is the modern KG component plus grounded application/evaluation infrastructure. The handbook's live NOTAM/SIGMET ingestion, ETOPS/MEL, 4D trajectories, new airway ontology, GNNs and geospatial dashboard require additional data or a separate product scope. They remain extensions, not completed aviation capabilities.

No grade, acceptance, authoritative aviation accuracy or contribution allocation is asserted. Existing authored contribution statements are retained as historical records; the team must confirm actual Iteration 2 contributions. AI-assisted modifications should be acknowledged under section 17 of the course brief, and every member should reproduce and explain them.

Implementation references: [RDFLib SPARQL](https://rdflib.readthedocs.io/en/stable/intro_to_sparql/), [OWL-RL closure](https://owl-rl.readthedocs.io/en/latest/OWLRL.html), [Anthropic Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages), and [TransE paper](https://papers.nips.cc/paper/5071-translating-embeddings-for-modeling-multi-relational-data).
