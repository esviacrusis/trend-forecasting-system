# Google Trends Stage 0 Output — Scope and Policy

**Completed:** 2026-12-01 21:19:20 PST  
**Scope:** Google Trends input for the Spring/Summer 2025 feature build  
**Database action:** None; Stage 0 policy confirmation only

## 1. Scope decision

Google Trends will be used as a pre-forecast input signal `X` for the SS2025 experiment.

Approved input window:

```text
2024-08-01 inclusive through 2024-12-01 exclusive
```

Equivalent business description:

```text
August 1 through November 30, 2024
```

## 2. Temporal roles

| Source | Role | Period |
|---|---|---|
| Vogue/runway | Input `X` | Shows held September–October 2024 |
| Instagram | Input `X` | August 1–November 30, 2024 |
| Twitter/X | Input `X` | August 1–November 30, 2024 |
| Google Trends | Input `X` | August 1–November 30, 2024 |
| Editorial | Validation `Y` | January 1–July 31, 2025 |
| Retail | Validation `Y` | January 1–July 31, 2025 |

Editorial and retail data from the validation window must not enter the same SS2025 feature vector.

## 3. Color-key policy

- `color_canonical` is the authoritative 267-color NBS reference.
- Canonical `color_canonical.color_id` is the relational key.
- Source color identifiers must be preserved separately from canonical IDs.
- Source IDs must be resolved through a controlled crosswalk.
- NBS numbers must not be inserted into `color_id` without canonical validation.
- Unmapped source colors remain in an audit output and are not force-mapped.

## 4. Run-lineage policy

Google Trends timeseries and signal builds require valid registered UUIDs in `runs`.

Run metadata should capture:

```text
source file or API batch
input date window
geography
Google Trends category
keyword/query configuration
NBS reference version
mapping version
aggregation version
```

Manual/development execution may create a run automatically. Controlled reruns and production jobs should use an explicit registered UUID.

## 5. Stage 0 exit criteria

| Check | Result |
|---|---|
| Target experiment | Pass: Spring/Summer 2025 |
| Input window | Pass: 2024-08-01 through 2024-11-30 |
| Google Trends role | Pass: pre-forecast input `X` |
| NBS authority | Pass: `color_canonical`, 267 records |
| Relational color key | Pass: canonical `color_id` |
| Run-lineage requirement | Pass: registered `run_id` |
| Editorial/retail leakage policy | Pass: validation `Y` only |
| Geography | Pending Stage 1 source-profile verification |
| Google Trends category | Pending Stage 1 source-profile verification |
| Daily/weekly source grain | Pending Stage 1 source-profile verification |
| Database changes performed | No |

## Stage 0 decision

Proceed to **Stage 1 — profile the Google Trends source package and verify geography, category, grain, date coverage, and color-key fields**.
