# LLM-only versus KG-grounded evaluation

Ten distinct submitted competency questions, same configured provider/model and JSON answer schema in both settings. Only the grounded setting receives retrieved rows and executed SPARQL. Offline KG answers are not LLM results.

| CQ | LLM only | LLM + KG | Correct (only / KG) | Evidence valid (only / KG) |
|---|---|---|---|---|
| CQ1 | success | success | False / True | False / True |
| CQ2 | success | success | False / True | False / True |
| CQ3 | success | success | False / True | False / True |
| CQ4 | success | success | False / True | False / True |
| CQ5 | success | success | False / True | False / True |
| CQ6 | success | success | False / True | False / True |
| CQ7 | success | success | False / True | False / True |
| CQ10 | success | success | False / True | False / True |
| CQ11 | success | success | False / True | False / True |
| CQ13 | success | success | False / True | False / True |

Correctness means the complete result rows match an independent Python query implementation, after actual SPARQL retrieval is cross-checked. Citation validation checks identifier coverage, not a semantic entailment judgement of free prose. Raw responses, prompts, usage and failures are in comparison.json. API errors and unexecuted calls are excluded from accuracy denominators.

The fictional snapshot cannot be reconstructed reliably from general aviation knowledge. Abstention by LLM-only is appropriate; this experiment measures access to snapshot-specific facts. Do not generalize it to all aviation questions or claim measured improvement until actual paired calls exist.

## Summary

```json
{
  "llm_only": {
    "successful_calls": 10,
    "exact_correct": 0,
    "accuracy": 0.0,
    "evidence_valid": 0,
    "macro_precision": 0.025,
    "macro_recall": 0.01,
    "statuses": {
      "success": 10
    }
  },
  "llm_plus_kg": {
    "successful_calls": 10,
    "exact_correct": 10,
    "accuracy": 1.0,
    "evidence_valid": 10,
    "macro_precision": 1.0,
    "macro_recall": 1.0,
    "statuses": {
      "success": 10
    }
  }
}
```

Null accuracy/precision/recall means no model responses were measured; it does not mean zero model accuracy.
