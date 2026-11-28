# Phase 2 embedding evaluation

Validation-selected models; test results over three fixed seeds by default. JSON includes exact splits, configurations and learning curves.

| Method | Test MRR mean ± std | Hits@1 | Hits@3 | Hits@10 |
|---|---|---|---|---|
| TransE | 0.346 ± 0.032 | 0.188 | 0.403 | 0.645 |
| Popularity (training degree) | 0.503 ± 0.083 | 0.366 | 0.586 | 0.747 |
| Geographic nearest | 0.399 ± 0.050 | 0.263 | 0.403 | 0.677 |
| Common neighbors | 0.467 ± 0.039 | 0.285 | 0.527 | 0.780 |
| Random | 0.200 ± 0.041 | 0.070 | 0.188 | 0.516 |
| TransE connectivity only | 0.342 ± 0.012 | 0.188 | 0.419 | 0.618 |

Rules rejected 692 / 1128 (61.35%) raw top-5 novel proposals. Accepted proposals remain hypotheses, outside the routing graph.

The connectivity-only ablation uses the selected full-model configuration and is not separately tuned. No claim of superiority is made when a baseline scores higher.

```json
{
  "task": "transductive recovery of curated undirected airport links",
  "split": "approximately 70/10/20; minimum observed training degree preserved",
  "selection": "validation filtered MRR, fixed four-config grid; no refit",
  "validation_filter": "train and validation positives only; test positives not consulted",
  "test_filter": "all known positives; both directions, average rank ties",
  "training": "typed corruptions excluding TRAIN positives and self-links; hidden positives may be sampled as unknown negatives",
  "features": "country, static category, runway bucket, operational status",
  "excluded": "HubAirport, segment nodes, reachability and feasibility",
  "limitations": "small curated graph; split std is not a confidence interval; TransE has symmetric-relation limitations; rejection rate is not link accuracy"
}
```
