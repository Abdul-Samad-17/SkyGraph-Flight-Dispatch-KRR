# Actual GraphDB verification

Endpoint: http://localhost:7200/repositories/flightdispatch

| Query | Result | Rows |
|---|---|---|
| q01_airports_in_pakistan.rq | PASS | 10 |
| q02_long_runways_filter.rq | PASS | 37 |
| q03_active_hazards_optional.rq | PASS | 32 |
| q04_neighbours_union.rq | PASS | 23 |
| q05_airports_per_country_aggregation.rq | PASS | 21 |
| q06_blocked_segments_per_cause.rq | PASS | 5 |
| q07_countries_behind_hazard_multihop.rq | PASS | 14 |
| q08_reachability_property_path.rq | PASS | 37 |
| q09_two_leg_feasible_routes.rq | PASS | 12 |
| q10_diversion_candidates_s1.rq | PASS | 18 |
| q11_atr_only_airports.rq | PASS | 2 |
| q12_suitable_airports_per_aircraft.rq | PASS | 6 |
| q13_ask_direct_feasibility.rq | PASS | 1 |
| q14_explain_blocked_segment.rq | PASS | 1 |
| q15_two_hop_suitable_airports.rq | PASS | 32 |
| q16_hub_airports.rq | PASS | 5 |
