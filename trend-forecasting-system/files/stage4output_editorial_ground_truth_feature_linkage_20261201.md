# Editorial Ground Truth Stage 4 Output — Feature Linkage

**Stage:** 4 — Link confirmed-positive candidates to engineered features  
**Execution date:** 2026-12-01  
**Status:** COMPLETE WITH UNMATCHED CANDIDATES  
**Database writes:** None

## 1. Linkage rule

Confirmed-positive candidates were matched to the engineered-feature run using:

```text
color_id
season = Spring
year = 2025
run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

## 2. Linkage results

| Measure | Result |
|---|---:|
| Confirmed-positive candidates | 21 |
| Engineered-feature rows in target run | 80 |
| Linked candidates | 5 |
| Unlinked candidates | 16 |
| Distinct linked feature IDs | 5 |
| Duplicate linked feature IDs | 0 |
| Feature run mismatch | 0 |
| Database writes | 0 |

The 5 candidates that linked successfully are:

| NBS ID | Canonical name | Editorial terms |
|---:|---|---|
| 7 | Pale pink | Powder Pink |
| 60 | Light grayish brown | Caffè Mocha; Mocha Mousse; Taupe |
| 181 | Light blue | Cerulean |
| 263 | White | White |
| 265 | Medium gray | Shimmering Silver |

## 3. Unlinked candidates

Sixteen valid editorial NBS candidates do not have a matching Spring 2025 feature row in the selected engineered-feature run. They are preserved in:

```text
files/stage4output_editorial_ground_truth_unlinked_candidates_20261201.csv
```

This is a coverage limitation, not an NBS mapping failure. The unlinked candidates must not be inserted into `editorial_ground_truth` because the destination table requires a valid `feature_id`.

## 4. Linked output

The 5 linked candidates are available in:

```text
files/stage4output_editorial_ground_truth_feature_linkage_20261201.csv
```

Each linked row includes:

- `feature_id`;
- canonical `color_id` and NBS name;
- Spring 2025 season/year;
- feature window;
- target feature run ID;
- article counts and source references;
- editorial outcome window;
- forecast cutoff; and
- linkage status.

## 5. Stage 4 decision

**Proceed to Stage 5 with the 5 linked candidates only.**

The 16 unlinked candidates remain in the audit output. They are not converted to negative labels and are not inserted into the final table.

Stage 5 will prepare the final `editorial_ground_truth` load rows using:

```text
feature_id
editorial_label = 1
label_source
label_method
notes
annotated_at
```

## 6. Traceability

- Stage 3 candidates: `files/stage3output_editorial_ground_truth_confirmed_positive_candidates_20261201.csv`
- Feature linkage script: `scripts/stage4_link_editorial_ground_truth_features.py`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Final destination: `public.editorial_ground_truth`

### Revision notation — 2026-12-01 23:45 PST

Stage 4 linked 5 of 21 confirmed-positive candidates to valid feature IDs and preserved 16 valid but unlinked candidates for audit. No labels were inserted into the database.
