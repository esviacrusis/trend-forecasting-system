# Spring 2025 Runway Color Impact Report

## Proxy-model ranking from the Trends-enabled engineered-feature run

| Field | Value |
|---|---|
| Feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Season / year | Spring 2025 |
| Feature window | 2024-08-01 through 2024-11-30 |
| Training rows | 80 runway color contexts |
| Target definition | Top 30% composite proxy score |
| Status | MVP baseline; not final outcome validation |

> **Key finding:** 24 of 80 runway color contexts were classified as high-impact candidates by the composite proxy. This is a model-generated prioritization, not confirmation of commercial success.

## 1. Executive summary

The proxy model combines runway prominence, runway look count, social engagement, platform coverage, velocity, persistence, and limited Google Trends information. It identifies candidate colors for further validation with editorial ground truth and retail adoption data.

The highest-ranked candidate is Black (NBS 267), followed by Brownish pink (NBS 33), Medium gray (NBS 265), Light gray (NBS 264), and Yellowish gray (NBS 93).

## 2. Proxy model results

| Measure | Result | Interpretation |
|---|---:|---|
| High-impact candidates | 24 of 80 | Top 30% by composite proxy score |
| Non-high-impact candidates | 56 of 80 | Below the proxy threshold |
| Google Trends coverage | 3 of 80 | Only three runway colors matched the Trends source |
| Editorial / retail labels | Not used | Validation-side outcomes remain separate |
| Time-based holdout | Not available | Only Spring 2025 is present |

## 3. High-impact NBS color candidates

These 24 colors exceeded the proxy threshold. The ranking is ordered by composite proxy score.

| Rank | NBS ID | Color name | Proxy score |
|---:|---:|---|---:|
| 1 | 267 | Black | 0.8374 |
| 2 | 33 | Brownish pink | 0.8133 |
| 3 | 265 | Medium gray | 0.7766 |
| 4 | 264 | Light gray | 0.7685 |
| 5 | 93 | Yellowish gray | 0.7609 |
| 6 | 193 | Bluish black | 0.7486 |
| 7 | 191 | Bluish gray | 0.7433 |
| 8 | 80 | Grayish yellowish brown | 0.7389 |
| 9 | 79 | Light grayish yellowish brown | 0.7315 |
| 10 | 9 | Pinkish white | 0.7229 |
| 11 | 62 | Dark grayish brown | 0.7040 |
| 12 | 10 | Pinkish gray | 0.6968 |
| 13 | 31 | Pale yellowish pink | 0.6918 |
| 14 | 187 | Dark grayish blue | 0.6835 |
| 15 | 266 | Dark gray | 0.6808 |
| 16 | 189 | Bluish white | 0.6613 |
| 17 | 63 | Light brownish gray | 0.6594 |
| 18 | 32 | Grayish yellowish pink | 0.6503 |
| 19 | 22 | Reddish gray | 0.6480 |
| 20 | 235 | Purplish black | 0.6380 |
| 21 | 232 | Light purplish gray | 0.6370 |
| 22 | 92 | Yellowish white | 0.6355 |
| 23 | 190 | Light bluish gray | 0.6353 |
| 24 | 233 | Purplish gray | 0.6060 |

## 4. Runway-only prominence view

This separate view ranks colors only by runway prominence and look count. It should not be confused with the composite proxy ranking.

| Rank | NBS ID | Color name | Runway prominence | Looks |
|---:|---:|---|---:|---:|
| 1 | 267 | Black | 15.288 | 31 |
| 2 | 264 | Light gray | 9.825 | 20 |
| 3 | 93 | Yellowish gray | 3.673 | 12 |
| 4 | 10 | Pinkish gray | 2.730 | 3 |
| 5 | 190 | Light bluish gray | 2.420 | 5 |
| 6 | 92 | Yellowish white | 2.268 | 8 |
| 7 | 33 | Brownish pink | 2.138 | 10 |
| 8 | 232 | Light purplish gray | 2.097 | 5 |
| 9 | 9 | Pinkish white | 2.070 | 4 |
| 10 | 184 | Very pale blue | 1.701 | 3 |

## 5. Model feature importance

| Feature | Importance |
|---|---:|
| Runway prominence | 0.2587 |
| Persistence | 0.2288 |
| Runway look count | 0.2254 |
| Instagram engagement | 0.1681 |
| Twitter engagement | 0.0907 |
| Velocity | 0.0251 |
| Google Trends average | 0.0022 |
| Time to peak | 0.0010 |

Google Trends has low observed importance in this run because only 3 of 80 rows contain Google Trends values. This should not be interpreted as evidence that Google Trends lacks predictive value.

## 6. Limitations and next validation step

- The proxy target is generated from the same engineered-feature data and is not editorial ground truth or retail adoption.
- The model was trained on one season/year, so no time-based holdout metrics were available.
- Google Trends coverage is limited to 13 source colors and matched only 3 of the 80 runway contexts.
- The 24 high-impact colors are candidates for validation, not confirmed commercial winners.
- The next validation step is to link these colors to editorial ground truth and retail adoption before final model evaluation.

## 7. Traceability

- Source engineered-feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Proxy model artifact: `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib`
- Model version: `model3_rf_proxylabel_v2`
- Canonical color reference: NBS-aligned `color_canonical` identifiers
