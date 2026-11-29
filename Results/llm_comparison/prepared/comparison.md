# LLM-only versus KG-grounded evaluation

Ten distinct submitted competency questions, same configured provider/model and JSON answer schema in both settings. Only the grounded setting receives retrieved rows and executed SPARQL. Offline KG answers are not LLM results.

| CQ | LLM only | LLM + KG | Correct (only / KG) | Evidence valid (only / KG) |
|---|---|---|---|---|
| CQ1 | not_run | not_run | pending / pending | pending / pending |
| CQ2 | not_run | not_run | pending / pending | pending / pending |
| CQ3 | not_run | not_run | pending / pending | pending / pending |
| CQ4 | not_run | not_run | pending / pending | pending / pending |
| CQ5 | not_run | not_run | pending / pending | pending / pending |
| CQ6 | not_run | not_run | pending / pending | pending / pending |
| CQ7 | not_run | not_run | pending / pending | pending / pending |
| CQ10 | not_run | not_run | pending / pending | pending / pending |
| CQ11 | not_run | not_run | pending / pending | pending / pending |
| CQ13 | not_run | not_run | pending / pending | pending / pending |

Correctness means the complete result rows match an independent Python query implementation, after actual SPARQL retrieval is cross-checked. Citation validation checks identifier coverage, not a semantic entailment judgement of free prose. Raw responses, prompts, usage and failures are in comparison.json. API errors and unexecuted calls are excluded from accuracy denominators.

The fictional snapshot cannot be reconstructed reliably from general aviation knowledge. Abstention by LLM-only is appropriate; this experiment measures access to snapshot-specific facts. Do not generalize it to all aviation questions or claim measured improvement until actual paired calls exist.

## Summary

```json
{
  "llm_only": {
    "successful_calls": 0,
    "exact_correct": 0,
    "accuracy": null,
    "evidence_valid": 0,
    "macro_precision": null,
    "macro_recall": null,
    "statuses": {
      "not_run": 10
    }
  },
  "llm_plus_kg": {
    "successful_calls": 0,
    "exact_correct": 0,
    "accuracy": null,
    "evidence_valid": 0,
    "macro_precision": null,
    "macro_recall": null,
    "statuses": {
      "not_run": 10
    }
  }
}
```

Null accuracy/precision/recall means no model responses were measured; it does not mean zero model accuracy.
