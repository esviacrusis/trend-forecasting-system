# Chapter 8 → Part 2 → Stage 2 — SS2026 NBS-Based Linkage Audit

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — NBS linkage succeeds; label conflicts require governance  
**Execution type:** Read-only NBS identity audit  
**Database writes:** None  
**Model retraining:** None

## 1. Corrected linkage method

The invalid numeric project `color_id` key was replaced with authoritative NBS identity:

```text
editorial nbs_number
        → colors.iscc_nbs_number
        → database colors.color_id
```

For the 41 rows with blank source `nbs_number`, the unique source `nbs_name` was matched to:

```text
colors.iscc_nbs_level3
```

## 2. NBS matching results

| Check | Result |
|---|---:|
| SS2026 editorial source rows | 183 |
| Rows matched by NBS number | 142 |
| Rows with blank source NBS number | 41 |
| Blank-number rows recovered by unique NBS name | 41 |
| Unresolved NBS rows | 0 |
| Canonical database NBS colors represented | 98 |
| Database writes | None |

The NBS reference is aligned with the database. The earlier numeric-ID mismatch is resolved by using NBS identity first.

## 3. Editorial-label conflict finding

Multiple editorial source terms sometimes map to one canonical NBS color. Among the 98 canonical NBS colors represented:

```text
22 canonical NBS colors have both editorial_label = 0 and editorial_label = 1
```

This means the source-level labels cannot be aggregated automatically to one binary label for those NBS colors without an approved conflict policy.

Examples include:

| Canonical NBS number | Source terms with mixed labels |
|---:|---|
| 265 | Cool Gray, Steel Gray, Dove Gray, Gray, Pewter |
| 92 | Ivory, Cream, Beige, Champagne |
| 54 | Caramel, Copper |
| 38 | Cognac, Chestnut, Paprika |
| 11 | Crimson, True Red, Cherry Red, Ruby, Brick Red, Tomato Red, Siren Red, Red |
| 4 | Rose Pink, Flamingo Pink, Hot Pink, Bubblegum Pink, Petal Pink, Ballet Pink, Shell Pink, Nude Pink, Pink, Baby Pink |
| 97 | Butter Yellow, Lemon, Canary, Golden Yellow, Daffodil, Lime, Yellow |

## 4. Linkage decision

The NBS-based identity linkage is valid. However, a canonical-color validation dataset cannot yet be finalized for the 22 conflicting NBS colors.

The correct treatment is:

- retain the NBS-based mapping;
- preserve every source term and article reference;
- mark conflicting canonical colors as `editorial_label = NULL` for binary metrics unless a documented aggregation rule is approved; and
- continue with non-conflicting canonical colors only after confirming the policy.

## 5. Stage outcome

| Outcome | Status |
|---|---|
| Numeric project-ID linkage | Rejected |
| NBS-based linkage | Pass |
| All 183 source rows NBS-resolved | Pass |
| Canonical-label conflicts | 22 colors |
| Metric-eligible dataset | Not finalized |
| Confusion matrix/ranking metrics | Not recalculated |
| Database ingestion | Not performed |

## 6. Required decision before Stage 3

Before creating the corrected metric-eligible set, approve one policy for the 22 conflicting canonical colors:

1. **Conservative policy:** set conflicting canonical NBS labels to `NULL` and exclude them from binary metrics; or
2. **Source-term policy:** preserve source terms as separate observations, but do not aggregate them to one canonical color label; or
3. **Approved aggregation rule:** define and document a deterministic rule for resolving mixed labels.

The recommended policy is the conservative policy because it avoids fabricating a canonical binary outcome.

## 7. Next action

After the conflict policy is approved, return to:

```text
Chapter 8 → Part 2 → Stage 3 — Create the corrected metric-eligible set
```

No database changes were made by this stage.
