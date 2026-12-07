# Chapter 7 → Part 3 → Stage 2 — Source coverage and drift monitoring plan

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **MONITORING PLAN APPROVED — NOT IMPLEMENTED**  
Execution type: governance design documentation

## Monitoring dimensions

| Monitoring area | Required checks | Trigger for review |
|---|---|---|
| Run lineage | Valid UUIDs, closed runs, unique feature/prediction grains | Missing/duplicate run linkage |
| Feature scope | Season/year, feature-window start/end, forecast cutoff | Any out-of-window record |
| NBS mapping | NBS number, Levels 1–3, reference version, mapping version | Unresolved or version-mixed rows |
| Social coverage | Instagram/Twitter extraction linkage and non-NULL metrics | Material coverage drop from prior run |
| Google Trends | Color coverage, date coverage, NULL/zero rates | Coverage below approved minimum |
| Runway coverage | Color rows, look counts, prominence distributions | Unexpected row or distribution shift |
| Outcome policy | Label policy version, 0/1/NULL counts, conflict count | Policy mismatch or unexplained class shift |
| Prediction distribution | Probability range, positive rate, adoption-curve distribution | Sudden score/threshold shift |
| Model calibration | Brier score, log loss, calibration curve after outcomes | Calibration degradation on holdout |
| Retail availability | Presence of approved SS outcome window and retailer coverage | Retail target used without approved data |

## Recommended quantitative controls

- Compare row coverage and NULL rates by season and run.
- Track NBS mapping status counts and conflicting-label counts.
- Track probability distribution percentiles and binary positive rate.
- Use population stability or rank-shift measures for recurring feature monitoring.
- Keep Google Trends coverage separate from social and runway coverage because it is currently sparse.
- Recalculate class balance before every training or retraining run.
- Store the exact artifact, policy, NBS, feature-run, and prediction-run identifiers in the monitoring report.

## Alert boundaries for the current research system

These are review triggers, not production thresholds:

- Any missing or reused run UUID: **block**.
- Any NBS reference or mapping-version mixture within a frozen run: **block**.
- Any editorial/retail outcome field entering pre-forecast features: **block**.
- Any unexplained source coverage change greater than 10 percentage points: **review**.
- Any unapproved policy-version change: **block future training**.
- Any model positive-rate change without a documented threshold or data explanation: **review**.

## Current baseline snapshot

- SS2026 feature rows: 236.
- Twitter/X coverage: 236/236.
- Instagram coverage: 234/236.
- Google Trends coverage: 12/236.
- Editorial evaluation denominator: 48.
- SS2026 retail outcome coverage: unavailable.

## Decision

The monitoring plan is approved as the governance reference. It is not yet implemented as an automated job or production alerting system.

## Next action

Proceed to Chapter 7 → Part 3 → Stage 3 to determine research-only, pilot, or production status.
