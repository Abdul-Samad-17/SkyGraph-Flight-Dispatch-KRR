# Three answer provenance examples

Explicit leaves are stored RDF facts; inferred nodes name a rule and its premise facts. Generated LLM prose is stored separately and is never a premise of a rule.

## CQ4

How many airports can each aircraft type use (runway suitability)?

- inferred R1: ["https://krr.example.org/fd/data/airport-OPIS", "https://krr.example.org/fd/ontology#isSuitableFor", "https://krr.example.org/fd/data/aircraft-A380-800"]
  - inferred R0: ["https://krr.example.org/fd/data/airport-OPIS", "https://krr.example.org/fd/ontology#longestRunwayM", {"value": "3658", "datatype": "http://www.w3.org/2001/XMLSchema#integer"}]
    - explicit : ["https://krr.example.org/fd/data/airport-OPIS", "https://krr.example.org/fd/ontology#hasRunway", "https://krr.example.org/fd/data/runway-OPIS-15-33"]
    - explicit : ["https://krr.example.org/fd/data/runway-OPIS-15-33", "https://krr.example.org/fd/ontology#runwayLengthM", {"value": "3658", "datatype": "http://www.w3.org/2001/XMLSchema#integer"}]
  - explicit : ["https://krr.example.org/fd/data/aircraft-A380-800", "https://krr.example.org/fd/ontology#minRunwayM", {"value": "3000", "datatype": "http://www.w3.org/2001/XMLSchema#integer"}]

## CQ5

Which route segments are blocked and by which active zone or hazard?

- inferred R2: ["https://krr.example.org/fd/data/segment-OPKC-OMDB", "https://krr.example.org/fd/ontology#blockedBy", "https://krr.example.org/fd/data/zone-RZ-ALPHA"]
  - explicit : ["https://krr.example.org/fd/data/segment-OPKC-OMDB", "https://krr.example.org/fd/ontology#crossesZone", "https://krr.example.org/fd/data/zone-RZ-ALPHA"]
  - explicit : ["https://krr.example.org/fd/data/zone-RZ-ALPHA", "http://www.w3.org/1999/02/22-rdf-syntax-ns#type", "https://krr.example.org/fd/ontology#RestrictedZone"]
  - explicit : ["https://krr.example.org/fd/data/zone-RZ-ALPHA", "https://krr.example.org/fd/ontology#isActive", {"value": "true", "datatype": "http://www.w3.org/2001/XMLSchema#boolean"}]

## CQ10

For a diversion scenario (A380, 1,500 km remaining), which airports are valid diversion candidates?

- inferred R5: ["https://krr.example.org/fd/data/scenario-S1", "https://krr.example.org/fd/ontology#hasDiversionCandidate", "https://krr.example.org/fd/data/airport-OPKC"]
  - explicit : ["https://krr.example.org/fd/data/scenario-S1", "https://krr.example.org/fd/ontology#forAircraft", "https://krr.example.org/fd/data/aircraft-A380-800"]
  - explicit : ["https://krr.example.org/fd/data/scenario-S1", "https://krr.example.org/fd/ontology#remainingRangeKm", {"value": "1500", "datatype": "http://www.w3.org/2001/XMLSchema#integer"}]
  - explicit : ["https://krr.example.org/fd/data/dist-S1-OPKC", "https://krr.example.org/fd/ontology#ofScenario", "https://krr.example.org/fd/data/scenario-S1"]
  - explicit : ["https://krr.example.org/fd/data/dist-S1-OPKC", "https://krr.example.org/fd/ontology#toAirport", "https://krr.example.org/fd/data/airport-OPKC"]
  - explicit : ["https://krr.example.org/fd/data/dist-S1-OPKC", "https://krr.example.org/fd/ontology#distanceKm", {"value": "318.8", "datatype": "http://www.w3.org/2001/XMLSchema#decimal"}]
  - inferred R1: ["https://krr.example.org/fd/data/airport-OPKC", "https://krr.example.org/fd/ontology#isSuitableFor", "https://krr.example.org/fd/data/aircraft-A380-800"]
    - inferred R0: ["https://krr.example.org/fd/data/airport-OPKC", "https://krr.example.org/fd/ontology#longestRunwayM", {"value": "3400", "datatype": "http://www.w3.org/2001/XMLSchema#integer"}]
      - explicit : ["https://krr.example.org/fd/data/airport-OPKC", "https://krr.example.org/fd/ontology#hasRunway", "https://krr.example.org/fd/data/runway-OPKC-07R-25L"]
      - explicit : ["https://krr.example.org/fd/data/runway-OPKC-07R-25L", "https://krr.example.org/fd/ontology#runwayLengthM", {"value": "3200", "datatype": "http://www.w3.org/2001/XMLSchema#integer"}]
      - explicit : ["https://krr.example.org/fd/data/airport-OPKC", "https://krr.example.org/fd/ontology#hasRunway", "https://krr.example.org/fd/data/runway-OPKC-07L-25R"]
      - explicit : ["https://krr.example.org/fd/data/runway-OPKC-07L-25R", "https://krr.example.org/fd/ontology#runwayLengthM", {"value": "3400", "datatype": "http://www.w3.org/2001/XMLSchema#integer"}]
    - explicit : ["https://krr.example.org/fd/data/aircraft-A380-800", "https://krr.example.org/fd/ontology#minRunwayM", {"value": "3000", "datatype": "http://www.w3.org/2001/XMLSchema#integer"}]
  - explicit : ["https://krr.example.org/fd/data/airport-OPKC", "https://krr.example.org/fd/ontology#isOperational", {"value": "true", "datatype": "http://www.w3.org/2001/XMLSchema#boolean"}]

