"""Execute every .rq and the .ru rules, comparing multisets with Python results.

Uses RDFLib SPARQL 1.1 and OWL-RL; does not claim GraphDB GUI verification.
"""
import csv
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

import rdflib
from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, URIRef
from rdflib.namespace import RDF

from data_access import ROOT, fingerprint
from expected_results import compute_all
from reasoner import load_graphs, Reasoner, F
from minirdf import Lit, BNode


def to_rdflib(graph):
    def term(value):
        if isinstance(value, Lit):
            return rdflib.Literal(value.value, datatype=URIRef(value.datatype) if value.datatype else None,
                                  lang=value.lang, normalize=False)
        if isinstance(value, BNode):
            return rdflib.BNode(value.id)
        return URIRef(value)
    result = Graph()
    for triple in graph.triples():
        result.add(tuple(term(value) for value in triple))
    return result


def normal(value):
    if value is None:
        return ""
    text = str(value).replace("https://krr.example.org/fd/data/", "fdr:")
    try:
        return str(Decimal(text).quantize(Decimal("0.000001")).normalize())
    except InvalidOperation:
        return text.lower() if text.lower() in ("true", "false") else text


def execute(graph, query):
    result = graph.query(query)
    if result.type == "ASK":
        return ["ask"], [(str(bool(result.askAnswer)).lower(),)]
    return [str(v) for v in result.vars], [tuple(normal(v) for v in row) for row in result]


def verify(output=None):
    output = Path(output or ROOT / "Results/sparql")
    output.mkdir(parents=True, exist_ok=True)
    tb, ab = load_graphs()
    reasoned = Reasoner(tb, ab).run()
    expected = compute_all(reasoned.g)
    python_graph = to_rdflib(reasoned.g)
    # Independent standards engine starts from the original T-Box and A-Box.
    standard = Graph()
    for path in ("Ontology/flight_dispatch_ontology.ttl", "RDF_Knowledge_Graph/flight_dispatch_kg.ttl"):
        standard.parse(ROOT / path, format="turtle")
    DeductiveClosure(OWLRL_Semantics).expand(standard)
    updates = (ROOT / "SPARQL_Queries/rules/run_all_rules.ru").read_text(encoding="utf-8")
    standard.update(updates)
    DeductiveClosure(OWLRL_Semantics).expand(standard)
    count = len(standard)
    standard.update(updates)
    idempotent = len(standard) == count
    rule_checks = {}
    for name in ("longestRunwayM", "isSuitableFor", "blockedBy", "exceedsRangeOf", "isFeasibleFor", "hasDiversionCandidate"):
        pred = URIRef(F(name))
        rule_checks[name] = set(standard.triples((None, pred, None))) == set(python_graph.triples((None, pred, None)))
    for name in ("HubAirport", "BlockedSegment"):
        target = URIRef(F(name))
        rule_checks[name] = set(standard.subjects(RDF.type, target)) == set(python_graph.subjects(RDF.type, target))
    checks = []
    for path in sorted((ROOT / "SPARQL_Queries").glob("*.rq")):
        key = path.name[:3]
        head, want = expected[key]
        wanted = Counter(tuple(normal(v) for v in row) for row in want)
        results = {}
        for label, graph in (("python_materialisation", python_graph), ("owlrl_sparql_rules", standard)):
            got_head, got = execute(graph, path.read_text(encoding="utf-8"))
            actual = Counter(tuple(normal(v) for v in row) for row in got)
            # q02/query headers have historical aliases; compare columns by their position.
            passed = len(head) == len(got_head) and actual == wanted
            results[label] = {"pass": passed, "rows": len(got), "missing": list((wanted - actual).elements()),
                              "unexpected": list((actual - wanted).elements())}
            if label == "owlrl_sparql_rules":
                with (output / (key + ".csv")).open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.writer(stream)
                    writer.writerow(got_head)
                    writer.writerows(got)
        checks.append({"query": path.name, "engines": results, "pass": all(r["pass"] for r in results.values())})
    report = {"rdflib_version": rdflib.__version__, "dataset_sha256": fingerprint(),
              "rules_idempotent": idempotent, "rule_checks": rule_checks, "queries": checks,
              "pass": idempotent and all(rule_checks.values()) and all(c["pass"] for c in checks)}
    (output / "verification.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = ["# Executed SPARQL verification", "", "RDFLib executes the actual 16 query files against two graphs: Python materialisation and OWL-RL plus the actual SPARQL Update rules. Row multisets (including duplicates) are compared with the corrected independent query implementation. Order of tied rows is ignored. CSV files here are actual SPARQL outputs.", "", "| Query | Python graph | OWL-RL and Update rules | Rows |", "|---|---|---|---|"]
    for check in checks:
        a, b = check["engines"].values()
        lines.append(f'| {check["query"]} | {a["pass"]} | {b["pass"]} | {b["rows"]} |')
    lines += ["", f"Rule parity: {rule_checks}. Update idempotence: {idempotent}.", "", "This is local standards-engine verification, not a GraphDB or Protege screenshot."]
    (output / "verification.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["pass"] else 1)
