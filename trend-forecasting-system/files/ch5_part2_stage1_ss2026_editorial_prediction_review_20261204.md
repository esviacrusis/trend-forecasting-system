# Chapter 5 → Part 2 → Stage 1 — SS2026 editorial prediction review

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **PASS**  
Execution type: read-only prediction review

Prediction run ID: `674dbba9-0931-49ec-8617-7460703f76e7`  
Feature run ID: `83204b96-7128-4dc4-9c58-89a923f6488e`

## Probability summary

- Reviewed rows: **236**
- Distinct colors: **236**
- Model versions: **1**
- Probability minimum: **0.047826**
- Probability maximum: **0.451514**
- Average probability: **0.125411**
- Positive labels at `>= 0.50`: **0**

| Probability band | Rows |
|---|---:|
| `>= 0.40` | 1 |
| `0.30–<0.40` | 3 |
| `0.20–<0.30` | 22 |
| `<0.20` | 210 |

## Top 20 probability scores

| Rank | color_id | Color | Probability | Predicted label | Adoption curve |
|---:|---:|---|---:|---|---|
| 1 | 263 | White | 0.451514 | False | unknown |
| 2 | 170 | Deep greenish blue | 0.393473 | False | unknown |
| 3 | 265 | Medium gray | 0.346734 | False | slow_burn |
| 4 | 267 | Black | 0.307114 | False | slow_burn |
| 5 | 107 | Moderate olive | 0.295857 | False | unknown |
| 6 | 33 | Brownish pink | 0.295733 | False | unknown |
| 7 | 11 | Vivid red | 0.290473 | False | unknown |
| 8 | 97 | Vivid greenish yellow | 0.282682 | False | unknown |
| 9 | 55 | Strong brown | 0.281987 | False | unknown |
| 10 | 4 | Light pink | 0.275545 | False | fast_spike |
| 11 | 132 | Deep yellowish green | 0.271933 | False | fast_spike |
| 12 | 237 | Strong reddish purple | 0.266495 | False | unknown |
| 13 | 147 | Very dark green | 0.259777 | False | fast_spike |
| 14 | 48 | Vivid orange | 0.241010 | False | unknown |
| 15 | 194 | Vivid purplish blue | 0.237935 | False | unknown |
| 16 | 47 | Dark grayish reddish brown | 0.224073 | False | unknown |
| 17 | 241 | Moderate reddish purple | 0.223256 | False | unknown |
| 18 | 20 | Dark grayish red | 0.222420 | False | unknown |
| 19 | 62 | Dark grayish brown | 0.219470 | False | unknown |
| 20 | 264 | Light gray | 0.211237 | False | volatile |

## Adoption-curve distribution

| Adoption curve | Rows |
|---|---:|
| `unknown` | 194 |
| `fast_spike` | 34 |
| `volatile` | 6 |
| `slow_burn` | 2 |

## Findings

- All 236 persisted predictions were reviewed.
- No color crossed the 0.50 binary threshold.
- The highest probability is a ranked score, not a confirmed editorial outcome.
- The prediction run contains no feature-run reuse and remains linked through `runs.params_json`.

## Interpretation boundary

The model generated a probability ranking, but the current threshold produced no positive binary predictions. This is a model-output finding, not evidence that SS2026 has no editorially successful colors. Outcome validation belongs to Chapter 6.

## Next action

Proceed to Chapter 5 → Part 2 → Stage 2 for persistence and idempotency verification.
