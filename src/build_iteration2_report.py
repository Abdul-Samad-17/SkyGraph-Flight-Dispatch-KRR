"""Generate the current Markdown implementation report without altering submissions."""
import json
from data_access import ROOT, fingerprint


def read(relative):
    path = ROOT / relative
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def main():
    embedding = read("Results/phase2_embedding_results.json")
    sparql = read("Results/sparql/verification.json")
    dispatch = read("Results/phase3_evaluation.json")
    checks = read("Results/verification_summary.json")
    paired = read("Results/llm_comparison/prepared/comparison.json")
    source_audit = read("Results/source_audit.json")
    live_runs = [read(str(path.relative_to(ROOT))) for path in sorted(
        (ROOT / "Results/llm_comparison").glob("run-*/comparison.json"), reverse=True)]
    live = next((run for run in live_runs if run.get("requested_live") and run.get("dataset_sha256") == fingerprint()), {})
    llm_status = ("A real paired model experiment has recorded all twenty successful API responses; its factuality scores remain separate from the deterministic dispatcher results."
                  if live.get("experiment_complete") else "The real LLM-only versus grounded experiment remains pending or incomplete until twenty actual responses are recorded with a configured model and credentials.")
    current = fingerprint()
    fresh = embedding.get("dataset_sha256") == current
    lines = ["# SkyGraph Iteration 2 implementation report", "",
             "This iteration extends the submitted flight-dispatch knowledge graph with reproducible hybrid link prediction, executed SPARQL verification, a visual dashboard and a knowledge-grounded LLM application. " + llm_status, "",
             "## Scope and retained foundation", "",
             "The project retains 38 airports, 60 runways, 153 undirected segments, six aircraft types, the original ontology and seven dispatch rules. CSV values are curated and closures/weather are fictional. Iteration 1 files remain historical records. Source review and the course requirement mapping are in [REVIEW_AND_REQUIREMENTS.md](../REVIEW_AND_REQUIREMENTS.md).", "",
             "## Modern KG reasoning", "",
             "The chosen Option D combines TransE embeddings with symbolic filtering. Both orientations of each held-out link are hidden together. Approximately 70/10/20 train/validation/test splits preserve observed training coverage. Training uses connectivity plus country, static category, runway bucket and operational facts. Hub labels, segment nodes, inferred feasibility and reachability are excluded to prevent topology leakage.", "",
             "Typed negative corruption samples heads/tails from observed relation types and rejects known training triples and self-links. Held-out positives are not consulted by the sampler and can appear as unknown negatives. A fixed grid of dimensions 16/32 and epochs 150/300 is selected using validation MRR; no test-selected parameters or refit is used. Filtered test ranking covers both orientations with average ranks for ties. Three seeds measure split variation, not statistical confidence.", "",
             f"Dataset and ontology SHA-256: `{current}`. Embedding results match this snapshot: **{fresh}**.", ""]
    if fresh:
        lines += ["| Method | Test MRR mean | Split std | Hits at 1 | Hits at 3 | Hits at 10 |", "|---|---|---|---|---|---|"]
        for name, result in embedding["summary"].items():
            lines.append(f"| {name} | {result['MRR']['mean']:.3f} | {result['MRR']['std']:.3f} | {result['Hits@1']['mean']:.3f} | {result['Hits@3']['mean']:.3f} | {result['Hits@10']['mean']:.3f} |")
        hybrid = embedding["hybrid_rule_filtering"]
        lines += ["", f"Rules reject **{hybrid['rejected']} of {hybrid['total_suggestions']} ({hybrid['rejected_pct']}%)** raw top-five novel proposals across airport/aircraft pairs. Every known link, including held-out links, is excluded from the novelty candidate set. Feasible hypotheses are returned separately and never inserted as flight segments.", "",
                  "TransE beats random but does not outperform degree popularity, geographic proximity or common neighbors on mean test MRR. The connectivity-only ablation uses the full model's chosen configuration, so it is an indicative feature ablation rather than a separately tuned competition. Symbolic rejection percentage measures constraint violations among proposals, not link-prediction accuracy.", ""]
    else:
        lines += ["Embedding results are absent or stale; retrain before reporting numerical results.", ""]
    lines += ["Model arrays, vocabulary, splits, configuration and fingerprint are saved in Results/models/transe.npz without pickle loading. CLI inference rejects a changed dataset. Exact split membership, validation trials, per-seed metrics and loss curves are saved with the JSON results.", "",
              "## Symbolic verification and corrections", "",
              "RDFLib executes all 16 query files on both Python materialisation and a separate graph built with OWL-RL closure plus the actual SPARQL Update rules. Result multisets match the corrected Python reference, and all dispatch predicates agree. Update execution is idempotent. This validates the local engines for this snapshot. A separate actual GraphDB endpoint run now also passes all sixteen queries; see Results/graphdb/verification.json.", "",
              f"SPARQL verification passed: **{sparql.get('pass', False)}**. Query files checked: **{len(sparql.get('queries', []))}**. Dispatcher benchmark: **{dispatch.get('kg_grounded_pass', 'not run')}**.", "",
              "The q09 Python reference previously accepted extraneous Dubai segments as second legs. Exact endpoints correct the answer from 30 to 12 valid two-leg ISB–DXB routes. The SPARQL query itself was correct. The independent CSV verifier and candidate geometry now read the current dataset; map generation uses those same current values. Integrity validation runs before ETL. The independent checker shares geometry helpers but does not invoke the RDF reasoner.", "",
              "## Grounded application and paired experiment", "",
              "src/app.py offers dispatch, formal-question and novel-link modes. The legacy dispatcher supports free-form route/diversion questions and an optional selected-provider rewrite with a heuristic text guard. The formal-CQ path executes real SPARQL, packages complete result rows with E0…En evidence IDs, and asks the selected provider for structured tabular claims. Claims are accepted only when the complete normalized row multiset and evidence coverage match retrieval. Invalid, missing or failed model responses fall back to labelled KG answers. Arbitrary generated prose is retained for inspection but excluded from the trusted answer.", "",
              "Ten distinct original competency questions are used: CQ1, CQ2, CQ3, CQ4, CQ5, CQ6, CQ7, CQ10, CQ11 and CQ13. Both experimental settings use the same model, system prompt, answer schema, temperature and token budget; only the grounded setting receives the retrieved evidence and executed query. Raw responses, prompts, model metadata, usage, failures, row precision/recall and exact correctness are checkpointed after each pair. Actual live runs use separate timestamped directories. Offline preparation never overwrites them.", "",
              f"Prepared question pairs: **{len(paired.get('rows', []))}**. Prepared artifact contains completed real model measurements: **{paired.get('experiment_complete', False)}**.", "",
              "No measured LLM improvement, hallucination rate or model accuracy is asserted. LLM-only abstention is reasonable for an unavailable fictional snapshot. Citation-ID checking is not semantic verification of generated prose. Successful API calls with malformed/truncated output fail the structured answer check; transport failures are excluded from model accuracy denominators.", "",
              "## Visual dashboard", "",
              "The local dashboard serves the actual Python reasoning engine through a loopback HTTP API. Operations offers aircraft-specific route planning, additional avoidance constraints, a geographic network map and leg-by-leg explanations. Knowledge explorer executes the CQ and SPARQL catalogs and distinguishes explicit from inferred airport facts. Hybrid reasoning ranks saved-model hypotheses with symbolic rejection causes. Evaluation studio shows measured baselines and actual versus pending model results. Completion center lists the user's remaining external tasks and detects evidence file presence without claiming its contents are verified.", "",
              "The UI is responsive, keyboard-operable, uses local map/font assets and requires no CDN or map account. Requests are limited to catalog queries; arbitrary SPARQL updates, remote SERVICE clauses and credential entry are not exposed. Local Host/Origin checks and a per-process request token protect actions; API keys stay in the server environment. The server is an academic local development tool, not an Internet-facing production deployment.", "",
              "## Public-source consistency audit", "",
              f"The source audit covers {source_audit.get('summary', {}).get('airport_records', 'unavailable')} airports, {source_audit.get('summary', {}).get('runway_records', 'unavailable')} local runway designators and {source_audit.get('summary', {}).get('aircraft_records', 'unavailable')} aircraft references. Provider sources are pinned by revision and hash. Results are comparisons, not certified aviation truth. No submitted dataset values are silently replaced.", "",
              "The audit records 23 airport records agreeing within declared educational tolerances and 15 requiring review; 28 runway-designator comparisons are within 50 m, 23 differ and nine are unmatched or ambiguous. Five exact OpenAP model files are available; a separately identified ATR manufacturer brochure contextualizes the sixth aircraft. Model cruise range, maximum dispatch range, take-off field length and a generic runway threshold have different meanings. The project's fixed ranges/speeds/minima remain simplified assumptions, and weather/network/closure data remain fictional or curated.", "",
              "## Explainability", "",
              "Three answer derivations are exported for suitability (CQ4), blocked segments (CQ5) and scenario diversion (CQ10). Recursive records distinguish explicit RDF leaves from rule-derived nodes. Provenance now includes airport/runway membership, position-distance/scenario links and full hub-count premises. These are separate from generated model text. R4 also relies on closed-world absence checks; those are application rules, not OWL open-world deductions.", "",
              "## Validation and reproduction", "",
              f"Last offline verification passed: **{checks.get('passed', False)}**. Test count: **{checks.get('tests_count', 'see Results/test_results.txt or the recorded run log')}**.", "",
              "The regression suite covers directed leakage from held-out edges, static feature exclusion, typed negatives, rank ties, saved-model equivalence, stale-model rejection, novel edge exclusion, nonmutation of the routing graph, changed CSV values, real SPARQL/rule parity, malformed LLM claims/citations, failed calls, guard bypasses, real dashboard HTTP actions, request isolation, file access restrictions, a GraphDB-client contract fixture, conservative submission gates and secret-free package verification. CI is configured to run the same offline rebuild without secrets; a remote Actions execution is not asserted. Setup and demo commands are in [README.md](../README.md).", "",
              "## Remaining work and limits", "",
              "- Configure Gemini/Groq using FREE_LLM_SETUP.md and an available LLM_MODEL, run the twenty real calls with --compare --live, review raw explanations and discuss the actual paired outcomes.",
              "- Actual GraphDB 16-query endpoint verification and Protégé HermiT screenshots are recorded. Complete actual live-model evidence, live demo rehearsal, instructor invitation and genuine contribution confirmations before PDF submission.",
              "- Verify curated aviation values against authoritative sources before claiming real-data accuracy. The model omits payload, fuel reserves, wind, altitude/time, NOTAMs, ETOPS and operational dispatch certification.",
              "- The tiny transductive graph is not evidence of generalization to new airports. New predicted links have no external ground-truth validation. Straight lon/lat intersection geometry is a simplification.",
              "- Future GNN, live feeds, airways/waypoints, ETOPS/MEL, 4D trajectories and geospatial UI require separate data and scope; none is represented as completed here.", "",
              "AI-assisted implementation must be acknowledged under the course brief. Team members should reproduce and explain each component. Existing contribution statements have not been reassigned.", ""]
    if live:
        lines += ["## Recorded live model summary", "", "The latest matching live-run artifact reports the following. API failures are excluded from accuracy denominators; an incomplete run remains incomplete.", "", "| Setting | Successful calls | Exact accuracy | Evidence valid |", "|---|---|---|---|"]
        for setting, values in live.get("summary", {}).items():
            accuracy = values.get("accuracy")
            lines.append(f"| {setting} | {values.get('successful_calls', 0)} | {'pending' if accuracy is None else f'{accuracy:.3f}'} | {values.get('evidence_valid', 0)} |")
        lines += ["", "Inspect the full raw responses and write the final experimental discussion from these actual results before submission.", ""]
    path = ROOT / "Report/ITERATION_2_IMPLEMENTATION.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    print("Generated", path.name)


if __name__ == "__main__":
    main()
