# Chapter 6 → Part 3 → Stage 2 — SS2026 editorial error analysis

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH TARGET-SPECIFIC LIMITATIONS**  
Execution type: read-only error analysis

## Editorial error profile

- Evaluation rows: **48**
- Actual positives: **19**
- Actual negatives: **29**
- True positives: **0**
- True negatives: **29**
- False positives: **0**
- False negatives: **19**

## Probability separation

| Actual group | Mean probability | Maximum probability | Minimum probability |
|---|---:|---:|---:|
| Actual editorial positive | 0.139331 | 0.451514 | 0.049908 |
| Actual editorial negative | 0.113413 | 0.175753 | 0.047826 |

## Highest-probability actual positives

| Color | Probability | Predicted label |
|---|---:|---|
| White | 0.451514 | 0 |
| Brownish pink | 0.295733 | 0 |
| Strong reddish purple | 0.266495 | 0 |
| Deep red | 0.170173 | 0 |
| Vivid reddish orange | 0.158850 | 0 |
| Very light yellowish green | 0.152439 | 0 |
| Brilliant greenish yellow | 0.140889 | 0 |
| Dark reddish purple | 0.121134 | 0 |
| Brilliant green | 0.106463 | 0 |
| Strong orange yellow | 0.105786 | 0 |

## Highest-probability actual negatives

| Color | Probability | Predicted label |
|---|---:|---|
| Brilliant yellowish green | 0.175753 | 0 |
| Purplish gray | 0.172513 | 0 |
| Deep reddish orange | 0.165641 | 0 |
| Pale yellowish pink | 0.160282 | 0 |
| Light yellowish brown | 0.158803 | 0 |
| Greenish black | 0.153448 | 0 |
| Deep reddish brown | 0.148923 | 0 |
| Grayish yellow | 0.145543 | 0 |
| Dark grayish green | 0.145315 | 0 |
| Dark reddish orange | 0.143475 | 0 |

## Findings

- All 19 evaluated editorial positives were false negatives at the 0.50 threshold.
- There were no false positives because the model produced no positive binary predictions.
- The probability distributions overlap substantially, indicating weak separation between the evaluated positive and negative groups.
- The highest-probability actual positive remains below 0.50, so threshold adjustment would change classification behavior but would not constitute model validation.

## Retail target status

Retail F1, ROC-AUC, PR-AUC, confusion matrix, and error analysis are unavailable for SS2026 because no SS2026 retail outcome dataset exists. The SS2025 retail model remains provisional and is not evaluated here.

## Decision

The principal editorial error mode is false negatives under the current threshold. This result is recorded for model governance and should not be interpreted as production performance because the evaluation set is partial and the model was trained on one season.

## Next action

Proceed to Chapter 6 → Part 3 → Stage 3 for comparison against the proxy baseline and explicit documentation of retail-validation absence.
