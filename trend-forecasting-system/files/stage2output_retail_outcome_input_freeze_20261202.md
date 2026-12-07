# Outcome Validation Integration Stage 2 Output — Retail Input Freeze

**Stage:** 2 — Freeze retail outcome input  
**Execution date:** 2026-12-02  
**Status:** COMPLETE  
**Database writes:** None

## 1. Frozen retail input

The approved retail outcome input is:

```text
files/stage5output_retail_outcome_training_dataset_20261202.csv
```

## 2. Validation results

| Check | Result |
|---|---:|
| Linked retail outcome rows | 40 |
| Distinct feature IDs | 40 |
| `retail_adoption_label = 1` | 40 |
| Negative labels | 0 |
| Feature window | 2024-08-01 through 2024-11-30 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| Feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Product counts populated | 0 |
| Adoption scores populated | 0 |

## 3. Frozen policy

The retail label means:

```text
validated in-window retail presence across at least one retailer
```

It does not represent unit sales, revenue, demand volume, or confirmed high commercial impact.

Product count and adoption intensity scores remain unavailable and will not be inferred.

## 4. Audit-only retail outcomes

The 96 retail outcomes without a matching feature row remain outside the frozen input:

```text
files/stage4output_retail_unlinked_outcomes_20261202.csv
```

They are not negative labels and will not be included in the 80-row outcome-validation join.

## 5. Stage 2 decision

**Retail input is frozen for Integration Stage 3.**

The next stage will create an 80-row left-join validation dataset containing:

```text
engineered_features
editorial_label
retail_adoption_label
```

Missing editorial or retail outcomes will remain `NULL`. No retail data will be added to `engineered_features`.

## 6. Traceability

- Integration Stage 1: `files/stage1output_editorial_ground_truth_ingestion_20261202.md`
- Retail input: `files/stage5output_retail_outcome_training_dataset_20261202.csv`
- Retail unlinked audit: `files/stage4output_retail_unlinked_outcomes_20261202.csv`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

### Revision notation — 2026-12-02 03:30 PST

Integration Stage 2 froze 40 linked retail presence outcomes, preserved 96 unlinked outcomes as audit-only, and confirmed that product-based scoring remains deferred. No data was changed.
