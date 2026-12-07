# Chapter 5 → Part 3 → Stage 0 — SS2026 editorial forecast summary

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **PASS**  
Execution type: read-only forecast summarization

Prediction run ID: `674dbba9-0931-49ec-8617-7460703f76e7`  
Feature run ID: `83204b96-7128-4dc4-9c58-89a923f6488e`

## Headline result

The editorial model produced **236** ranked SS2026 color probabilities. The highest probability is **0.451514** and no color reached the binary high-impact threshold of `0.50`.

## Probability distribution

- Minimum: **0.047826**
- Maximum: **0.451514**
- Average: **0.125411**
- Positive predictions at `>= 0.50`: **0**

| Probability band | Rows |
|---|---:|
| `>= 0.40` | 1 |
| `0.30–<0.40` | 3 |
| `0.20–<0.30` | 22 |
| `<0.20` | 210 |

## Top 20 ranked colors

| Rank | color_id | NBS # | Canonical name | L1 | L2 | L3 | Probability | Label | Curve |
|---:|---:|---:|---|---|---|---|---:|---|---|
| 1 | 263 | 263 | White | White | White | White | 0.451514 | False | unknown |
| 2 | 170 | 170 | Deep greenish blue | Blue | Greenish blue | Deep greenish blue | 0.393473 | False | unknown |
| 3 | 265 | 265 | Medium gray | Gray | Gray | Medium gray | 0.346734 | False | slow_burn |
| 4 | 267 | 267 | Black | Black | Black | Black | 0.307114 | False | slow_burn |
| 5 | 107 | 107 | Moderate olive | Olive | Olive | Moderate olive | 0.295857 | False | unknown |
| 6 | 33 | 33 | Brownish pink | Pink | Yellowish pink | Brownish pink | 0.295733 | False | unknown |
| 7 | 11 | 11 | Vivid red | Red | Red | Vivid red | 0.290473 | False | unknown |
| 8 | 97 | 97 | Vivid greenish yellow | Yellow | Greenish yellow | Vivid greenish yellow | 0.282682 | False | unknown |
| 9 | 55 | 55 | Strong brown | Brown | Brown | Strong brown | 0.281987 | False | unknown |
| 10 | 4 | 4 | Light pink | Pink | Pink | Light pink | 0.275545 | False | fast_spike |
| 11 | 132 | 132 | Deep yellowish green | Green | Yellowish green | Deep yellowish green | 0.271933 | False | fast_spike |
| 12 | 237 | 237 | Strong reddish purple | Purple | Reddish purple | Strong reddish purple | 0.266495 | False | unknown |
| 13 | 147 | 147 | Very dark green | Green | Green | Very dark green | 0.259777 | False | fast_spike |
| 14 | 48 | 48 | Vivid orange | Orange | Orange | Vivid orange | 0.241010 | False | unknown |
| 15 | 194 | 194 | Vivid purplish blue | Blue | Purplish blue | Vivid purplish blue | 0.237935 | False | unknown |
| 16 | 47 | 47 | Dark grayish reddish brown | Brown | Reddish brown | Dark grayish reddish brown | 0.224073 | False | unknown |
| 17 | 241 | 241 | Moderate reddish purple | Purple | Reddish purple | Moderate reddish purple | 0.223256 | False | unknown |
| 18 | 20 | 20 | Dark grayish red | Red | Red | Dark grayish red | 0.222420 | False | unknown |
| 19 | 62 | 62 | Dark grayish brown | Brown | Brown | Dark grayish brown | 0.219470 | False | unknown |
| 20 | 264 | 264 | Light gray | Gray | Gray | Light gray | 0.211237 | False | volatile |

## Interpretation

The model output is a ranked editorial-impact probability, not a confirmed editorial result, sales forecast, or demand-intensity estimate. The highest-ranked colors should be treated as candidates for later SS2026 editorial validation. Editorial outcomes are handled in Chapter 6.

## Limitations carried forward

- Google Trends coverage is sparse in the feature run.
- Two rows lack Instagram weighted engagement.
- The model was trained on a single SS2025 season and has no time-based holdout metrics.
- No SS2026 retail outcome dataset is available.

## Next action

Proceed to Chapter 5 → Part 3 → Stage 1 for the coverage-aware forecast report.
