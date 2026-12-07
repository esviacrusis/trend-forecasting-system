# Retail Part 2 Stage 3 Output — Provisional Adoption Labels

**Stage:** 3 — Apply retail adoption policy  
**Execution date:** 2026-12-02  
**Status:** COMPLETE / PROVISIONAL POSITIVE PRESENCE LABELS  
**Database writes:** None

## 1. Applied policy

The provisional retail presence rule is:

```text
retail_adoption_label = 1
when:
  - NBS mapping is validated;
  - the observation period is 2025-01-01 through 2025-07-31;
  - retail observations are greater than zero; and
  - at least one retailer is represented.
```

No negative labels were created. Absence from the available retail source is not treated as confirmed non-adoption.

## 2. Results

| Measure | Result |
|---|---:|
| Input aggregate rows | 136 |
| `retail_adoption_label = 1` | 136 |
| Unlabeled/insufficient rows | 0 |
| Negative labels | 0 |
| Adoption scores computed | 0 |
| Product count available | 0 rows |
| Outcome window | 2025-01-01 through 2025-07-31 |

All 136 rows satisfy the provisional presence rule. The label means **observed validated retail presence**, not high commercial demand or sales success.

## 3. Score limitation

`retail_adoption_score` remains blank because `retail_product_count` is missing from all Stage 4 aggregate rows. The output retains observation counts and retailer counts, but no intensity score is fabricated.

A future score may be added after product-count lineage is reconciled or after a separate score policy based explicitly on observation count and retailer breadth is approved.

## 4. Population decision

The Stage 4 publish aggregate was used as the authoritative label population because it is the validated publish-ready output. The Stage 3 row-level population remains audit evidence only.

Population reconciliation output:

```text
files/stage3output_retail_adoption_label_reconciliation_20261202.csv
```

Decision summary:

- 136 Stage 4 aggregate colors used for provisional labels;
- 16 Stage 3-only colors retained as audit-only records;
- no Stage 3/Stage 4 discrepancy was silently discarded.

## 5. Output

```text
files/stage3output_retail_adoption_labeled_20261202.csv
```

The output contains the Stage 2 aggregate metrics plus:

```text
retail_adoption_label
retail_label_method
retail_label_status
retail_label_reason
```

## 6. Stage 3 decision

**Proceed to Stage 4 — link provisional retail outcomes to engineered features.**

The label remains provisional and outcome-side. It will not be inserted into `engineered_features`.

## 7. Traceability

- Stage 2 report: `files/stage2output_retail_adoption_aggregated_20261202.md`
- Stage 2 aggregate: `files/stage2output_retail_adoption_aggregated_20261202.csv`
- Stage 3 script: `scripts/stage3_label_retail_adoption.py`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Final training/evaluation output: Stage 5

### Revision notation — 2026-12-02 01:00 PST

Stage 3 applied the provisional validated-presence rule to 136 publish-aggregate colors. All received label `1`; no negative labels or adoption scores were created. No data was changed in the database.
