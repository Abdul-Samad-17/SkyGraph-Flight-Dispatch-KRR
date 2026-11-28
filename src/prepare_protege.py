"""Combine the original schema and original A-Box for optional Protégé inspection."""
from rdflib import Graph
from data_access import ROOT


def main():
    graph = Graph()
    for path in ("Ontology/flight_dispatch_ontology.ttl", "RDF_Knowledge_Graph/flight_dispatch_kg.ttl"):
        graph.parse(ROOT / path, format="turtle")
    output = ROOT / "Results/protege_combined.ttl"
    graph.serialize(output, format="turtle")
    print(f"Wrote {len(graph)} original schema/instance triples to {output}")
    print("No Python inferences added. Run the actual reasoner in Protégé and record its real outcome.")


if __name__ == "__main__":
    main()
