# Retail Part 2 Stage 4 Output — Feature Linkage

**Stage:** 4 — Link retail outcomes to engineered features  
**Execution date:** 2026-12-02  
**Status:** COMPLETE WITH UNLINKED OUTCOMES  
**Database writes:** None

## 1. Linkage rule

Provisional retail outcomes were matched to engineered features using:

```text
color_id
season = Spring
year = 2025
run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

## 2. Linkage results

| Measure | Result |
|---|---:|
| Retail outcome rows | 136 |
| Engineered-feature rows in target run | 80 |
| Linked retail outcomes | 40 |
| Unlinked retail outcomes | 96 |
| Distinct linked feature IDs | 40 |
| Duplicate linked feature IDs | 0 |
| Feature-run mismatches | 0 |
| Database writes | 0 |

The 40 linked rows have one valid feature ID each and retain the 2025 retail outcome window and 2024 feature window.

## 3. Unlinked outcomes

Ninety-six validated retail color outcomes do not have a matching color row in the selected 80-row engineered-feature run. They are preserved in:

```text
files/stage4output_retail_unlinked_outcomes_20261202.csv
```

These records are not discarded and are not treated as negative outcomes. They may reflect retail colors not observed in the runway-derived feature population.

## 4. Linked output

```text
files/stage4output_retail_feature_linkage_20261202.csv
```

Each linked row contains:

- `feature_id`;
- canonical NBS `color_id`;
- Spring 2025 season/year;
- feature run ID;
- provisional retail adoption label;
- retail observation and retailer counts;
- outcome window;
- source stage/file; and
- linkage status.

## 5. Important limitations

- `retail_product_count` remains blank for all linked rows.
- `retail_adoption_score` remains blank; no intensity score was fabricated.
- The labels represent validated in-window retail presence, not sales or demand.
- The 96 unlinked outcomes must not be converted into negative labels.

## 6. Stage 4 decision

**Proceed to Stage 5 with the 40 linked retail outcomes only.**

Stage 5 will prepare the outcome-side retail training dataset for later joining with editorial ground truth and engineered features. It will not modify `engineered_features`.

## 7. Traceability

- Stage 3 labels: `files/stage3output_retail_adoption_labeled_20261202.csv`
- Stage 3 report: `files/stage3output_retail_adoption_labeled_20261202.md`
- Linkage script: `scripts/stage4_link_retail_outcomes_features.py`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Destination training/evaluation output: Stage 5

### Revision notation — 2026-12-02 01:30 PST

Stage 4 linked 40 of 136 provisional retail outcomes to the selected engineered-feature run and preserved 96 unlinked outcomes for audit. No data was changed.
