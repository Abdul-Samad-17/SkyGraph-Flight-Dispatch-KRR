# Evidence collection

Only save screenshots actually captured from the working application. Dashboard captures can be created during UI verification. GraphDB, Protege and Anthropic captures require those actual applications/results; placeholders do not count.

Use `.png`, `.jpg` or `.jpeg` with the exact base names below. The Completion center detects file presence and explicitly does not certify contents.

| Base filename | What must be visible |
|---|---|
| 01_dashboard_operations | KHI–UET–DXB route, B737-800, 1861.0 km, blocked direct-leg explanation |
| 02_dashboard_knowledge | CQ7, actual SPARQL-derived table with 12 results, provenance label |
| 03_dashboard_hybrid | ISB / ATR72 proposals with both accepted and rejected examples and causes |
| 04_dashboard_evaluation | Actual embedding/baseline values and honest LLM status |
| 05_graphdb_repository | Selected flightdispatch repository and configured inference ruleset |
| 06_graphdb_import | Successful schema/A-Box import, filenames and selected repository |
| 07_graphdb_query_q09 | Actual q09 query and 12 result rows in GraphDB |
| 08_graphdb_inference | Actual blockedBy/suitability derivation query after rules run |
| 09_graphdb_visual_graph | OPIS airport with actual connectedTo, hasRunway and locatedIn neighbors |
| 10_protege_hierarchy | Actual loaded ontology and Airport/Aircraft/Airspace class hierarchy |
| 11_protege_properties | connectedTo symmetric or hasRunway inverse with domains/ranges |
| 12_protege_reasoner | Actual reasoner result, including any limitation/error rather than hiding it |
| 13_anthropic_comparison | Actual live run metrics and nonzero measured responses; never show API key |

Include the generated GraphDB CSV/JSON outputs and the full live Anthropic comparison JSON alongside screenshots. See COMPLETION_GUIDE.md for exact steps, expected values, fallback modes and troubleshooting.

Recorded locally on 28 November: screenshots 01–12. Screenshot 08 shows the actually derived GraphDB blockedBy cause. Screenshot 11 selects symmetric/transitive networkReachable. Screenshot 13 remains pending the actual configured Anthropic experiment. Desktop and narrow layouts were inspected; viewport overrides restored.
