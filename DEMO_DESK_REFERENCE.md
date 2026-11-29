# SkyGraph live demo desk reference

Updated for the instructor's 29 November instructions. Bring this reference, the ontology and the configured laptop. Video is optional and cannot replace live execution.

## Problem and representation

SkyGraph computes a shortest route after symbolic rules exclude legs that violate curated aircraft range, runway, operational status and active airspace/weather constraints. This is an academic snapshot with fictional hazards, not an operational dispatch system.

## TBox is the vocabulary and axioms

`Ontology/flight_dispatch_ontology.ttl` contains 259 schema triples.

```text
Airport
  InternationalAirport
  RegionalAirport
  HubAirport (membership derived by R6)
AircraftType
  WidebodyAircraft
  NarrowbodyAircraft
  TurbopropAircraft
RouteSegment
  BlockedSegment (membership derived by R2)
AirspaceZone
  RestrictedZone
    ProhibitedZone
  AdvisoryZone
Runway | Country | WeatherHazard | DispatchScenario | PositionDistance

Airport --hasRunway--> Runway --runwayOf--> Airport
Airport --locatedIn--> Country
RouteSegment --connectsFrom/connectsTo--> Airport
RouteSegment --crossesZone--> AirspaceZone
RouteSegment --affectedByHazard--> WeatherHazard
DispatchScenario --forAircraft--> AircraftType
PositionDistance --ofScenario--> DispatchScenario
PositionDistance --toAirport--> Airport
```

Datatype properties include latitude, longitude, iataCode, icaoCode, runwayLengthM, minRunwayM, rangeKm, isOperational, isActive and severity. Derived relations include isSuitableFor, blockedBy, exceedsRangeOf, isFeasibleFor and hasDiversionCandidate.

hasRunway/runwayOf are inverses. connectedTo is symmetric. networkReachable is symmetric and transitive. Airport, Runway and AircraftType are disjoint categories. Existential/cardinality axioms express schema constraints; they do not replace numeric rules or CSV validation. Schema namespace: https://krr.example.org/fd/ontology#.

## ABox is named individuals and stored facts

`RDF_Knowledge_Graph/flight_dispatch_kg.ttl` contains 2,105 original instance triples, exceeding 500 without schema or inferred facts. Named instances include airport-OPIS, aircraft-A380-800 and segment-OPKC-OMDB under https://krr.example.org/fd/data/.

The OPIS/ISB row stores latitude 33.5607 and longitude 72.8516. Runway rows link it to the 3,658 m runway. Run `src/live_demo.py trace --airport OPIS` to print the actual CSV/runway rows, exact stored RDF URI/triples and original graph count. Use actual output for the demo rather than a typed example.

## What inference adds

- R0 computes longest runway; R1 compares it with the aircraft threshold. ISB's 3,658 m runway meets the A380's 3,000 m threshold, deriving isSuitableFor.
- R2 combines a crossing with an active restricted zone or sufficiently severe active hazard. KHI-DXB crossing active RZ-ALPHA derives blockedBy and BlockedSegment membership.
- R5 combines scenario S1, remaining range, position-distance facts, suitability and operational status to derive a diversion candidate such as KHI.

These conclusions are absent from the original ABox and appear after reasoning. `src/live_demo.py proofs` labels explicit premises, inferred nodes and rule IDs. OWL uses open-world reasoning; R4's absence checks for blockers/range violations are closed-world application decisions. The schema is not a real-world safety proof.

## Queries and runtime changes

q01 retrieves Pakistan airports; q02 filters runway lengths; q05 aggregates countries; q06 retrieves blocked legs; q09 finds two-leg ISB-DXB A380 paths (12 current results); q10 retrieves S1 diversion candidates; q14 explains the KHI-DXB blocker; q16 lists hubs. All sixteen original query files remain available.

Edit the practice query's threshold from 3500 to 4000 and rerun it. Query edits change retrieval. Dataset edits require ETL, reasoning, model/results refresh and server restart.

## Modern reasoning and limitations

TransE uses translation-based embedding scores. Undirected edges are split before both orientations are added. Validation MRR selects configuration; filtered bidirectional test ranks are measured for seeds 7/17/27. Full-graph hub labels are excluded to avoid leakage. TransE mean MRR is 0.346; popularity is 0.503: explain that the simple baseline wins. Rules reject 61.35% of raw top-five novel suggestions; rejection rate is not prediction accuracy. Suggestions remain hypotheses outside the real route graph.

Formal CQs execute catalog SPARQL and attach evidence IDs. Generated structured rows are checked against retrieval; prose still requires review. Unseen free-text questions resolve supported airport/aircraft entities and retrieve a bounded neighbourhood. This is not a general natural-language SPARQL planner. An unavailable live fuel price should cause abstention. Missing facts are not proof of real-world absence.

## Individual viva

Explain a real contribution with files and a representative commit link. Review and acknowledge AI-assisted implementation. Every member should distinguish TBox/ABox/inferred output, modify a query, reproduce setup and explain a weak result. Do not create empty or falsely attributed partner commits.
