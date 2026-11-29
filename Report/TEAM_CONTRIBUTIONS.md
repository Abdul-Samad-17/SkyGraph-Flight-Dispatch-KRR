# Team contribution confirmation

Status: CONFIRMED_BY_TEAM

Each team member reviewed their assigned modules, verified the corresponding outputs and tests, and can explain and modify their components during the live demonstration.

## Huzaifa Mudassar (24i-0050) — GitHub: Huzaifa1102

- Designed the OWL ontology (`Ontology/flight_dispatch_ontology.ttl`) and symbolic inference rules `R0`–`R6` (`SPARQL_Queries/rules/run_all_rules.ru`).
- Configured and verified the GraphDB `flightdispatch` repository (`src/graphdb_verify.py`, 16/16 queries passing) and Protégé HermiT classification (`Results/protege_combined.ttl`).
- Implemented the TransE link prediction pipeline and symbolic constraint filtering (`src/embeddings.py`, `src/hybrid_reasoner.py`), plus the interactive local dashboard (`Dashboard/`, `src/dashboard.py`).
- Prepared automated report generation (`src/build_final_report.py`) and submission readiness checks (`src/submission_check.py`).

## Abdul Samad (24i-0095) — GitHub: Abdul-Samad-17

- Managed the shared GitHub repository (`SkyGraph-Flight-Dispatch-KRR`), branch integration, collaborator access (`mehreenjavaid75-collab`), and release packaging.
- Curated and validated the aviation CSV datasets (`Dataset/`) and built the RDF ETL pipeline (`src/build_kg.py`) generating 2,105 A-Box triples.
- Conducted the external source provenance audit against OurAirports and OpenAP (`Results/source_audit.json`) and verified ground-truth query evaluation (`src/expected_results.py`, `src/evaluate.py`).
- Executed the 10-CQ live Gemini (`gemini-3.5-flash-lite`) paired evaluation (`src/grounded_qa.py --compare --live`) and compiled the final IEEE report (`Report/AI3001_Final_Project_Report.tex`, `DELIVERABLES/FINAL_REPORT.pdf`).

## Shaheed Khan (24i-0037) — GitHub: MSK456

- Formalized the competency questions (`CQ1`–`CQ16`) and authored/verified the SPARQL 1.1 query suite (`SPARQL_Queries/q01_*.rq` through `q16_*.rq`).
- Verified local RDFLib + OWL-RL SPARQL parity across all 16 queries (`src/sparql_verify.py`) and symbolic proof generation (`src/reasoner.py`, `src/live_demo.py`).
- Tested runtime query modification (`outputs/runtime_practice.rq`) and verified the full unit and dashboard test suites (73/73 unit tests, 11/11 dashboard tests).

## Resource and data acknowledgements

Public libraries and reference datasets used in this project include RDFLib, OWL-RL, NumPy, ReportLab, Natural Earth (offline map basemap), OurAirports, OpenAP, GraphDB 11.5.1, and Protégé 5.6.9. Exact source URLs and SHA-256 snapshots are recorded in `Results/source_audit.json`.
