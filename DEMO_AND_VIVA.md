# Required external recording: 3–5 minutes

- 0:00–0:30: state the flight-dispatch problem, curated snapshot and repository/code version.
- 0:30–1:20: Operations: plan Karachi to Dubai for B737-800; show why the direct segment is blocked and inspect the feasible route proof.
- 1:20–2:00: Knowledge explorer: execute CQ7 and show its SPARQL and 12 actual rows; briefly show the GraphDB repository and Protégé hierarchy.
- 2:00–2:40: Hybrid reasoning: explain a rejected and feasible novel proposal, then show measured MRR and strongest-baseline limitation.
- 2:40–3:30: Evaluation studio: show actual completed 10-CQ paired results and inspect a raw response/citation. Explain one grounding benefit or failure from your measured run.
- 3:30–4:30: enter a new airport/aircraft question in Knowledge explorer with Anthropic enabled. Show retrieved triples, generated response and evidence IDs. Ask about an unavailable fact (e.g. A320 live fuel price at Islamabad) and explain insufficient evidence.
- 4:30–5:00: state limitations and actual team roles. End within five minutes.

Upload the recording externally, test instructor access, and put its URL in Report/submission_metadata.json before rebuilding the consolidated PDF. The longer rehearsal guide follows; it is not the required recording length.

---

# SkyGraph demo and viva playbook

Use this as a rehearsal plan. Each member should understand the whole pipeline and be able to explain the part they actually worked on. Do not memorize numerical claims without checking the packaged results.

## Before the demonstration

- Run offline verification; inspect current test and query results. Start the dashboard, GraphDB and Protégé before screen sharing. Use the correct repository and schema.
- Keep `Results/llm_comparison/` actual live outputs available. If no real API run exists, state that it remains pending; offline KG answers are not model results.
- Close unrelated windows. Hide credentials and terminal history containing sensitive information. Use adequate zoom and readable table sizes.
- Have source files, current report, ontology, query files, three provenance examples and evidence folder open. Disable no system protections for the demo.

## Suggested 10–12 minute walkthrough

| Time | Action | Explanation |
|---|---|---|
| 0:00–1:00 | Introduce the problem and dataset | Spatially short routes can violate explicit aircraft/runway/airspace constraints. This is a curated academic snapshot with fictional hazards. |
| 1:00–2:30 | Operations: KHI → DXB, B737-800 | Direct 1188 km leg crosses RZ-ALPHA. Rules eliminate it; Dijkstra finds KHI–UET–DXB at 1861.0 km. Show each leg and R4. |
| 2:30–3:15 | Operations: ISB → GIL, ATR72 | No route is the correct output because this snapshot marks GIL nonoperational. The system does not invent a feasible connection. |
| 3:15–4:30 | Knowledge explorer: CQ7 | Actual SPARQL produces 12 two-leg feasible routes; expand the query and evidence. Explain the corrected Python reference bug if asked. |
| 4:30–6:00 | GraphDB and Protégé | Show actual import/rules/query and class/property hierarchy, then a genuine reasoner outcome. Distinguish numeric application rules from OWL reasoning. |
| 6:00–7:30 | Hybrid lab: ISB / ATR72 | TransE ranks missing-link hypotheses. Rules reject range/airspace violations and explain causes. Accepted predictions do not alter operational routing. |
| 7:30–9:00 | Evaluation studio | Three seeded splits, validation selection, filtered MRR/Hits metrics and baselines. Popularity outperforms TransE; report it honestly. |
| 9:00–10:30 | Real Anthropic experiment | Show a measured live run and compare factual rows/evidence. Explain failures and abstention. If unavailable, show clearly labelled saved real responses. |
| 10:30–12:00 | Provenance, limitations and contributions | Show explicit facts → rule → inferred fact. Name real work and acknowledge resources/AI assistance. |

## Three proof explanations to rehearse

1. **Suitability (R0/R1):** ISB has runway lengths in the A-Box; R0 computes the maximum. A380 minimum runway is a simplified aircraft fact. Comparing 3658 ≥ 3000 yields isSuitableFor. Show runway ownership and length premises. Suitability alone does not imply current operational clearance.
2. **Blockage (R2):** KHI–DXB crosses RZ-ALPHA; the zone is restricted and active. R2 derives blockedBy and BlockedSegment. R4 cannot mark the segment feasible. The active zone is fictional scenario knowledge.
3. **Diversion (R5):** S1 has aircraft, remaining range and position-distance facts. A candidate must be operational, runway-compatible and within remaining range. Show the recursive premises in Results/llm_comparison/prepared/provenance_examples.json. Diversion candidates do not include a full emergency trajectory clearance model.

## Questions and answers

**Why use a KG instead of just a CSV/database?** CSVs remain the source. RDF gives explicit entity relationships and shared identifiers; OWL/schema relationships support inferred classes/properties, while rules derive feasibility. Queries and derivation traces make the reasoning inspectable. Do not claim relational databases cannot express any of these checks.

**T-Box versus A-Box?** T-Box defines classes, properties, hierarchies and restrictions; A-Box contains airports, aircraft, segments and scenario values. Derived facts are stored separately. The custom reasoner implements a stated subset, not all of OWL.

**Which reasoning constructs matter?** Subclass propagation, subproperty propagation, domain/range typing, inverse properties, symmetric connectivity and transitive network reachability. Numeric comparisons and closed-world absence checks are application rules.

**Why can't OWL alone derive all routes?** This implementation's runway/range comparisons, polygon crossings, aggregation and shortest-path optimization are explicit application procedures. OWL uses open-world semantics; the feasibility engine additionally assumes this finite snapshot is complete for its checks.

**What changed from Iteration 1?** Validation-controlled embedding evaluation, typed negative sampling, prevention of topology leakage, novel-vs-recovery separation, actual SPARQL/Update verification, stricter structured LLM claims, paired experiment infrastructure, source audit, visual dashboard and evidence workflow.

**What was wrong with the 30-row q09 reference?** If the first leg's intermediate airport was DXB, a weak containment check admitted unrelated DXB segments as the supposed second leg. Requiring the exact two endpoints produces 12 true ISB–intermediate–DXB paths. Actual SPARQL already returned 12.

**How does TransE work?** Entity and relation vectors receive low distance for plausible h+r≈t triples. Margin-ranking training pushes true training facts below typed corrupted triples. This implementation uses squared L2 distance, batch-mean hinge gradients and entity norm constraints. The target airport link is undirected, so both orientations train together and average scoring is used.

**How is leakage prevented?** Both orientations of a hidden edge are removed; segment reification, full-graph HubAirport and reachability/feasibility features are excluded. Approximately 70/10/20 train/validation/test splits preserve training node coverage. Parameters are selected on validation, not test. This is transductive: airport identities and static attributes are known.

**Can negatives be false negatives?** Yes. Known training positives and self-links are excluded, but held-out positives are intentionally unknown to the sampler. Unobserved routes are not guaranteed real negatives. A tiny curated graph cannot settle generalization.

**What are MRR and Hits?** MRR averages reciprocal target ranks. Hits@k measures targets ranked at or above k. Filtered evaluation removes other known positive alternatives; average rank handles ties. Both directions are evaluated. Split standard deviation is not a confidence interval or proof of significance.

**Did the model beat baselines?** It beats random in the recorded experiment but not the strongest degree-popularity baseline. The neural component demonstrates distributed candidate generation; symbolic filtering supplies explicit constraint checks. Rejection rate is not prediction accuracy.

**What exactly does the LLM do?** The formal-CQ application executes a real query, passes result evidence and a consistent output schema to Anthropic, then validates complete returned tabular claims and citation IDs. Unsupported claims trigger KG fallback. Generated prose is separately retained and not treated as proven. The free-form routing CLI's guard is less strict and heuristic.

**Is LLM-only disadvantaged by fictional hazards?** It lacks snapshot-specific facts, so abstention can be appropriate. The experiment measures the benefit of supplying this knowledge, not a universal model-quality ranking. Both settings must use the same requested model and output schema.

**Are the airports/weather real operational data?** Airports are real entities with curated values; route network, closures and hazards are scenario data. Source audit records provider differences. OurAirports/OpenAP references are not a dispatch certification; runway minima and fixed aircraft performance are simplified.

**Does the system model fuel across the entire trip?** It limits each leg by a simplified maximum range and assumes possible intermediate stops/refuelling. It does not simulate reserves, payload, weather, ETOPS or continuous-flight fuel burn.

**Why isn't every passing predicted link usable?** Geometry and simplified aircraft checks are necessary within the scenario, but no airway authorization, airline schedule or real route validation exists for those new hypotheses. They are never inserted into RouteSegment facts.

**Can you modify it live?** Explain a safe edit such as a copy of a hazard activity flag or aircraft limit, then rebuild and retrain as needed. Changing the dataset invalidates saved-model fingerprints. Use a separate demo branch and restore/reproduce the intended snapshot; do not manually edit results to match expectations.

## What each member should be able to show

- Open their actual changed/reviewed files and explain the effect.
- Run a relevant command and interpret its real output, including a negative case.
- Follow one provenance chain and identify explicit vs inferred vs generated content.
- Explain one limitation and one reproducibility control.
- State resources and AI assistance honestly. Commit count alone is not a contribution explanation.

## Fallback plan

If Internet/API is unavailable, continue the offline dashboard and show a saved **actual** model run if one exists. If GraphDB or a reasoner fails, show the real error and separately present local standards-engine verification; do not claim the substitute is the same GUI evidence. If no real external run was completed, disclose the pending part and use the completion guide to finish it before submission.
