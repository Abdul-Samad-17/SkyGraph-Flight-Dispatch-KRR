"""Leakage-controlled TransE link recovery and symbolic filtering of novel proposals."""
import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
import numpy as np
from routing import DispatchKG, F, FDR, TRUE, py, SEVERITY_THRESHOLD
from geometry import haversine_km, segment_crosses_polygon
from data_access import ROOT, fingerprint, polygons

RES = ROOT / "Results"
SEED = 7
RELATIONS = ["connectedTo", "locatedIn", "type", "runwayClass", "operational"]


def runway_bucket(m):
    return "bucket-short" if m < 2000 else "bucket-medium" if m < 3000 else "bucket-long" if m < 3700 else "bucket-xlong"


def build_dataset(kg):
    g = kg.g
    edges = sorted({tuple(sorted(kg.seg_endpoints(s))) for s in kg.segments})
    side = []
    for a in sorted(kg.airports.values()):
        side.append((a, "locatedIn", g.value(a, F("locatedIn"))))
        for kind in ("InternationalAirport", "RegionalAirport"):
            if F(kind) in g.types(a):
                side.append((a, "type", F(kind)))
        side.append((a, "runwayClass", FDR + runway_bucket(py(g.value(a, F("longestRunwayM"))))))
        side.append((a, "operational", FDR + ("yes" if TRUE in g.objects(a, F("isOperational")) else "no")))
    return edges, side


def split_edges(und, kg=None, frac=0.2, seed=SEED):
    """Hide both orientations together, retaining min(original degree, 2) per node."""
    if not 0 <= frac < 1:
        raise ValueError("Holdout fraction must be in [0, 1)")
    degree = Counter(node for edge in und for node in edge)
    minimum = {node: min(2, count) for node, count in degree.items()}
    order = sorted(und)
    random.Random(seed).shuffle(order)
    hidden = []
    for a, b in order:
        if len(hidden) >= round(frac * len(und)):
            break
        if degree[a] > minimum[a] and degree[b] > minimum[b]:
            hidden.append((a, b))
            degree[a] -= 1
            degree[b] -= 1
    return [edge for edge in sorted(und) if edge not in set(hidden)], sorted(hidden)


class TransE:
    def __init__(self, n_ent, n_rel, dim=32, seed=SEED):
        if min(n_ent, n_rel, dim) < 1:
            raise ValueError("Entity, relation and dimension counts must be positive")
        rng = np.random.default_rng(seed)
        bound = 6 / np.sqrt(dim)
        self.E = rng.uniform(-bound, bound, (n_ent, dim))
        self.E /= np.maximum(np.linalg.norm(self.E, axis=1, keepdims=True), 1)
        self.R = rng.uniform(-bound, bound, (n_rel, dim))
        self.R /= np.maximum(np.linalg.norm(self.R, axis=1, keepdims=True), 1e-9)
        self.dim, self.history = dim, []

    def score(self, h, r, t):
        return np.sum((self.E[h] + self.R[r] - self.E[t]) ** 2, axis=-1)

    def link_score(self, a, b):
        return (self.score(a, 0, b) + self.score(b, 0, a)) / 2

    @staticmethod
    def negative_choices(triples, neg_pool=None):
        known = set(map(tuple, triples))
        heads = {r: sorted({h for h, rel, _ in known if rel == r}) for _, r, _ in known}
        tails = {r: sorted({t for _, rel, t in known if rel == r}) for _, r, _ in known}
        if neg_pool is not None:
            heads[0] = tails[0] = sorted(neg_pool)
        choices = {}
        for h, r, t in sorted(known):
            options = [(v, r, t) for v in heads[r] if (v, r, t) not in known and (r != 0 or v != t)]
            options += [(h, r, v) for v in tails[r] if (h, r, v) not in known and (r != 0 or v != h)]
            if options:
                choices[(h, r, t)] = options
        return choices

    def fit(self, triples, n_ent, epochs=300, lr=0.02, margin=1.0, batch=128, seed=SEED, neg_pool=None):
        if epochs < 1 or batch < 1 or lr <= 0:
            raise ValueError("Epochs, batch size and learning rate must be positive")
        rng = np.random.default_rng(seed)
        # Typed corruptions exclude only TRAIN positives. Hidden edges remain unknown.
        choices = self.negative_choices(triples, neg_pool)
        train = np.asarray(list(choices), dtype=int)
        if not len(train):
            raise ValueError("No valid typed negative corruptions")
        for epoch in range(epochs):
            losses, order = [], rng.permutation(len(train))
            for offset in range(0, len(train), batch):
                positive = train[order[offset:offset + batch]]
                negative = np.asarray([choices[tuple(t)][rng.integers(len(choices[tuple(t)]))] for t in positive])
                h, r, t = positive.T
                nh, nr, nt = negative.T
                pos = self.E[h] + self.R[r] - self.E[t]
                neg = self.E[nh] + self.R[nr] - self.E[nt]
                loss = margin + np.sum(pos ** 2, axis=1) - np.sum(neg ** 2, axis=1)
                losses.extend(np.maximum(loss, 0).tolist())
                mask = (loss > 0)[:, None]
                gp, gn = 2 * pos * mask / len(positive), 2 * neg * mask / len(positive)
                np.add.at(self.E, h, -lr * gp)
                np.add.at(self.E, t, lr * gp)
                np.add.at(self.R, r, -lr * gp)
                np.add.at(self.E, nh, lr * gn)
                np.add.at(self.E, nt, -lr * gn)
                np.add.at(self.R, nr, lr * gn)
                self.E /= np.maximum(np.linalg.norm(self.E, axis=1, keepdims=True), 1)
            if epoch == 0 or (epoch + 1) % 25 == 0 or epoch == epochs - 1:
                self.history.append({"epoch": epoch + 1, "mean_hinge_loss": float(np.mean(losses))})
        return self


def prepare(kg, seed=SEED, side_facts=True):
    edges, side = build_dataset(kg)
    remaining, test = split_edges(edges, frac=0.2, seed=seed)
    train, validation = split_edges(remaining, frac=0.125, seed=seed + 1)
    if not test or not validation:
        raise ValueError("Dataset too small for non-empty validation and test splits")
    airports = sorted(kg.airports.values())
    entities = sorted(set(airports) | {v for a, _, o in side for v in (a, o)})
    eid = {e: i for i, e in enumerate(entities)}
    triples = [(eid[a], 0, eid[b]) for a, b in train] + [(eid[b], 0, eid[a]) for a, b in train]
    if side_facts:
        triples += [(eid[a], RELATIONS.index(r), eid[o]) for a, r, o in side]
    return dict(edges=edges, side=side, train=train, validation=validation, test=test,
                airports=airports, entities=entities, eid=eid, triples=triples)


def scorers(kg, model, data, seed):
    eid, airports = data["eid"], data["airports"]
    neighbors = {a: set() for a in airports}
    for a, b in data["train"]:
        neighbors[a].add(b)
        neighbors[b].add(a)
    location = {a: (py(kg.g.value(a, F("latitude"))), py(kg.g.value(a, F("longitude")))) for a in airports}
    def random_score(a, b):
        key = f"{seed}|{'|'.join(sorted((a, b)))}".encode()
        return int.from_bytes(hashlib.sha256(key).digest()[:8], "big") / 2**64
    return {"TransE": lambda a, b: float(model.link_score(eid[a], eid[b])),
            "Popularity (training degree)": lambda a, b: -len(neighbors[b]),
            "Geographic nearest": lambda a, b: haversine_km(*location[a], *location[b]),
            "Common neighbors": lambda a, b: -len(neighbors[a] & neighbors[b]), "Random": random_score}


def ranking_metrics(edges, airports, known_edges, scorer):
    known, ranks = {frozenset(e) for e in known_edges}, []
    for a, b in edges:
        for head, target in ((a, b), (b, a)):
            candidates = [c for c in airports if c != head and (c == target or frozenset((head, c)) not in known)]
            scores = {c: scorer(head, c) for c in candidates}
            better = sum(scores[c] < scores[target] - 1e-12 for c in candidates if c != target)
            ties = sum(abs(scores[c] - scores[target]) <= 1e-12 for c in candidates if c != target)
            ranks.append(1 + better + ties / 2)
    if not ranks:
        return dict(MRR=None, MeanRank=None, queries=0, **{"Hits@1": None, "Hits@3": None, "Hits@10": None})
    values = np.asarray(ranks)
    return {"MRR": round(float(np.mean(1 / values)), 6), "Hits@1": float(np.mean(values <= 1)),
            "Hits@3": float(np.mean(values <= 3)), "Hits@10": float(np.mean(values <= 10)),
            "MeanRank": float(np.mean(values)), "queries": len(ranks)}


def train(kg, data, dim=32, epochs=300, seed=SEED):
    return TransE(len(data["entities"]), len(RELATIONS), dim, seed).fit(
        data["triples"], len(data["entities"]), epochs=epochs, seed=seed,
        neg_pool=[data["eid"][a] for a in data["airports"]])


def run_experiment(kg=None, dim=32, epochs=300, verbose=True, seed=SEED):
    """Compatibility API for a fixed configuration; benchmark() selects on validation."""
    kg = kg or DispatchKG()
    data = prepare(kg, seed)
    model = train(kg, data, dim, epochs, seed)
    metrics = {name: ranking_metrics(data["test"], data["airports"], data["edges"], sc)
               for name, sc in scorers(kg, model, data, seed).items()}
    info = dict(entities=len(data["entities"]), train_edges=len(data["train"]),
                validation_edges=len(data["validation"]), test_edges=len(data["test"]),
                dim=dim, epochs=epochs, seed=seed, metrics=metrics, loss=model.history)
    if verbose:
        print(json.dumps(info, indent=2))
    return kg, model, data["eid"], data["entities"], data["airports"], data["train"], data["test"], info


def symbolic_check(kg, a, b, ac):
    """Hypothetical direct leg; acceptance never creates a route segment."""
    if a not in kg.airports.values() or b not in kg.airports.values() or ac not in kg.aircraft.values():
        return ["unknown airport or aircraft"]
    if a == b:
        return ["self-links are not allowed"]
    g, why = kg.g, []
    distance = haversine_km(py(g.value(a, F("latitude"))), py(g.value(a, F("longitude"))),
                            py(g.value(b, F("latitude"))), py(g.value(b, F("longitude"))))
    if distance > py(g.value(ac, F("rangeKm"))):
        why.append("distance %.1f km exceeds range %d km" % (distance, py(g.value(ac, F("rangeKm")))))
    for airport in (a, b):
        if not g.has(airport, F("isSuitableFor"), ac):
            why.append("%s runway too short" % kg.code(airport))
        if TRUE not in g.objects(airport, F("isOperational")):
            why.append("%s not operational" % kg.code(airport))
    p1 = (py(g.value(a, F("longitude"))), py(g.value(a, F("latitude"))))
    p2 = (py(g.value(b, F("longitude"))), py(g.value(b, F("latitude"))))
    if not hasattr(kg, "candidate_polygons"):
        kg.candidate_polygons = polygons()
    for uri, poly in sorted(kg.candidate_polygons.items()):
        if TRUE not in g.objects(uri, F("isActive")) or not segment_crosses_polygon(p1, p2, poly):
            continue
        if F("RestrictedZone") in g.types(uri):
            why.append("would cross active restricted zone '%s'" % kg.name(uri))
        if F("WeatherHazard") in g.types(uri) and py(g.value(uri, F("severity"))) >= SEVERITY_THRESHOLD:
            why.append("would cross active hazard '%s'" % kg.name(uri))
    return why


def suggest_links(kg, model, eid, airports, train_e, airport_iata, aircraft_text, k=5, mode="novel"):
    if k < 1 or mode not in ("novel", "recovery"):
        raise ValueError("k must be positive; mode must be novel or recovery")
    a, ac = kg.find_airport(airport_iata), kg.find_aircraft(aircraft_text)
    if a is None or ac is None:
        return {"error": "unknown airport or aircraft"}
    excluded = {frozenset(e) for e in train_e} if mode == "recovery" else set(kg.seg_by_pair)
    candidates = [b for b in airports if b != a and frozenset((a, b)) not in excluded]
    ordered = sorted(candidates, key=lambda b: (float(model.link_score(eid[a], eid[b])), b))
    evaluated = []
    for b in ordered:
        why = symbolic_check(kg, a, b, ac)
        evaluated.append(dict(airport=kg.code(b), transe_score=float(model.link_score(eid[a], eid[b])),
                              accepted=not why, reasons=why, status="hypothesis_only"))
    return dict(origin=kg.code(a), aircraft=kg.name(ac), mode=mode, suggestions=evaluated[:k],
                feasible_suggestions=[r for r in evaluated if r["accepted"]][:k],
                notice="Predictions are hypotheses. They do not create segments or authorize flights.")


def hybrid_stats(kg, model, eid, airports, train_e, k=5):
    by_ac = {}
    for key in sorted(kg.aircraft):
        candidates = [r for a in airports for r in suggest_links(kg, model, eid, airports, train_e,
                      kg.code(a), key, k)["suggestions"]]
        rejected = sum(not r["accepted"] for r in candidates)
        by_ac[key] = dict(suggestions=len(candidates), rejected_by_rules=rejected,
                          rejected_pct=round(100 * rejected / len(candidates), 2) if candidates else 0)
    total = sum(r["suggestions"] for r in by_ac.values())
    rejected = sum(r["rejected_by_rules"] for r in by_ac.values())
    return dict(mode="novel (all known edges excluded)", k=k, total_suggestions=total, rejected=rejected,
                rejected_pct=round(100 * rejected / total, 2) if total else 0, by_aircraft=by_ac)


def save_model(path, model, data, config):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = dict(format=1, dataset_sha256=fingerprint(), relations=RELATIONS, config=config,
                **{k: data[k] for k in ("entities", "airports", "train", "validation", "test")})
    np.savez_compressed(path, E=model.E, R=model.R, metadata=np.asarray(json.dumps(meta)))


def load_model(path, check_data=True):
    with np.load(path, allow_pickle=False) as artifact:
        meta = json.loads(str(artifact["metadata"]))
        if meta.get("format") != 1 or meta.get("relations") != RELATIONS:
            raise ValueError("Unsupported model format")
        if check_data and meta["dataset_sha256"] != fingerprint():
            raise ValueError("Dataset changed; retrain embeddings before suggesting links")
        model = TransE(len(meta["entities"]), len(RELATIONS), artifact["E"].shape[1])
        model.E, model.R = artifact["E"].copy(), artifact["R"].copy()
    return model, meta


def benchmark(seeds=(7, 17, 27)):
    kg, runs = DispatchKG(), []
    for seed in seeds:
        data, trials, best = prepare(kg, seed), [], None
        for dim, epochs in ((16, 150), (16, 300), (32, 150), (32, 300)):
            model = train(kg, data, dim, epochs, seed)
            score = ranking_metrics(data["validation"], data["airports"], data["train"] + data["validation"],
                                    scorers(kg, model, data, seed)["TransE"])
            trials.append(dict(dim=dim, epochs=epochs, validation=score))
            if best is None or score["MRR"] > best[0]:
                best = score["MRR"], model, dict(dim=dim, epochs=epochs, seed=seed)
        _, model, config = best
        metrics = {name: ranking_metrics(data["test"], data["airports"], data["edges"], sc)
                   for name, sc in scorers(kg, model, data, seed).items()}
        ablated = prepare(kg, seed, side_facts=False)
        ablation_model = train(kg, ablated, config["dim"], config["epochs"], seed)
        metrics["TransE connectivity only"] = ranking_metrics(data["test"], data["airports"], data["edges"],
                                                            scorers(kg, ablation_model, ablated, seed)["TransE"])
        runs.append(dict(seed=seed, selected_config=config, validation_trials=trials, metrics=metrics,
                         train_edges=len(data["train"]), validation_edges=len(data["validation"]),
                         test_edges=len(data["test"]), loss=model.history,
                         splits={k: [[kg.code(a), kg.code(b)] for a, b in data[k]] for k in ("train", "validation", "test")}))
        if seed == seeds[0]:
            save_model(RES / "models/transe.npz", model, data, config)
            hybrid = hybrid_stats(kg, model, data["eid"], data["airports"], data["train"])
            demo = suggest_links(kg, model, data["eid"], data["airports"], data["train"], "ISB", "ATR72")
        print(f"seed={seed}, selected={config}, test MRR={metrics['TransE']['MRR']}", flush=True)
    summary = {name: {metric: dict(mean=float(np.mean([r["metrics"][name][metric] for r in runs])),
                                   std=float(np.std([r["metrics"][name][metric] for r in runs])))
                      for metric in ("MRR", "Hits@1", "Hits@3", "Hits@10")} for name in runs[0]["metrics"]}
    protocol = dict(task="transductive recovery of curated undirected airport links",
                    split="approximately 70/10/20; minimum observed training degree preserved",
                    selection="validation filtered MRR, fixed four-config grid; no refit",
                    validation_filter="train and validation positives only; test positives not consulted",
                    test_filter="all known positives; both directions, average rank ties",
                    training="typed corruptions excluding TRAIN positives and self-links; hidden positives may be sampled as unknown negatives",
                    features="country, static category, runway bucket, operational status",
                    excluded="HubAirport, segment nodes, reachability and feasibility",
                    limitations="small curated graph; split std is not a confidence interval; TransE has symmetric-relation limitations; rejection rate is not link accuracy")
    result = dict(dataset_sha256=fingerprint(), numpy_version=np.__version__, runs=runs, summary=summary,
                  hybrid_rule_filtering=hybrid, demo_ISB_ATR72=demo, protocol=protocol)
    RES.mkdir(exist_ok=True)
    (RES / "phase2_embedding_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = ["# Phase 2 embedding evaluation", "", "Validation-selected models; test results over three fixed seeds by default. JSON includes exact splits, configurations and learning curves.", "", "| Method | Test MRR mean ± std | Hits@1 | Hits@3 | Hits@10 |", "|---|---|---|---|---|"]
    for name, v in summary.items():
        lines.append(f"| {name} | {v['MRR']['mean']:.3f} ± {v['MRR']['std']:.3f} | {v['Hits@1']['mean']:.3f} | {v['Hits@3']['mean']:.3f} | {v['Hits@10']['mean']:.3f} |")
    lines += ["", f"Rules rejected {hybrid['rejected']} / {hybrid['total_suggestions']} ({hybrid['rejected_pct']}%) raw top-5 novel proposals. Accepted proposals remain hypotheses, outside the routing graph.", "", "The connectivity-only ablation uses the selected full-model configuration and is not separately tuned. No claim of superiority is made when a baseline scores higher.", "", "```json", json.dumps(protocol, indent=2), "```"]
    (RES / "phase2_embedding_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suggest", metavar="AIRPORT")
    parser.add_argument("--aircraft", default="ATR72")
    parser.add_argument("--model", type=Path, default=RES / "models/transe.npz")
    parser.add_argument("--seeds", type=int, nargs="+", default=[7, 17, 27])
    args = parser.parse_args()
    if args.suggest:
        model, meta = load_model(args.model)
        kg = DispatchKG()
        result = suggest_links(kg, model, {e: i for i, e in enumerate(meta["entities"])}, meta["airports"],
                               meta["train"], args.suggest, args.aircraft)
        print(json.dumps(result, indent=2))
        if "error" in result:
            raise SystemExit(2)
    else:
        benchmark(tuple(dict.fromkeys(args.seeds)))


if __name__ == "__main__":
    main()
