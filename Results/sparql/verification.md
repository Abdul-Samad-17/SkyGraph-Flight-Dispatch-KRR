# Executed SPARQL verification

RDFLib executes the actual 16 query files against two graphs: Python materialisation and OWL-RL plus the actual SPARQL Update rules. Row multisets (including duplicates) are compared with the corrected independent query implementation. Order of tied rows is ignored. CSV files here are actual SPARQL outputs.

| Query | Python graph | OWL-RL and Update rules | Rows |
|---|---|---|---|
| q01_airports_in_pakistan.rq | True | True | 10 |
| q02_long_runways_filter.rq | True | True | 37 |
| q03_active_hazards_optional.rq | True | True | 32 |
| q04_neighbours_union.rq | True | True | 23 |
| q05_airports_per_country_aggregation.rq | True | True | 21 |
| q06_blocked_segments_per_cause.rq | True | True | 5 |
| q07_countries_behind_hazard_multihop.rq | True | True | 14 |
| q08_reachability_property_path.rq | True | True | 37 |
| q09_two_leg_feasible_routes.rq | True | True | 12 |
| q10_diversion_candidates_s1.rq | True | True | 18 |
| q11_atr_only_airports.rq | True | True | 2 |
| q12_suitable_airports_per_aircraft.rq | True | True | 6 |
| q13_ask_direct_feasibility.rq | True | True | 1 |
| q14_explain_blocked_segment.rq | True | True | 1 |
| q15_two_hop_suitable_airports.rq | True | True | 32 |
| q16_hub_airports.rq | True | True | 5 |

Rule parity: {'longestRunwayM': True, 'isSuitableFor': True, 'blockedBy': True, 'exceedsRangeOf': True, 'isFeasibleFor': True, 'hasDiversionCandidate': True, 'HubAirport': True, 'BlockedSegment': True}. Update idempotence: True.

This is local standards-engine verification, not a GraphDB or Protege screenshot.
