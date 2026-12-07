# Stage 3 SS2024 Editorial NBS Mapping

**Execution date:** 2026-12-02  
**Status:** Complete; mapping output only  
**Canonical standard:** 267 active ISCC-NBS records

## Results

| Mapping status | Terms |
|---|---:|
| `mapped_exact_single_candidate` | 0 |
| `ambiguous_multiple_nbs_candidates` | 3 |
| `unmapped_no_exact_nbs_vocabulary_match` | 35 |
| **Total observations** | **38** |

## Example terms by status

```text
{
  "unmapped_no_exact_nbs_vocabulary_match": [
    "Dark Cherry Red",
    "Pastels",
    "Icy Blush",
    "Espresso Bean",
    "Brooding Burgundy",
    "Black Cherry",
    "Cobalt",
    "Watercress",
    "Navy",
    "Cool Gray",
    "Fondant Pink",
    "Ivory"
  ],
  "ambiguous_multiple_nbs_candidates": [
    "Pink",
    "Orange",
    "Purple"
  ]
}
```

## Method and limitations

- Exact matching used active NBS canonical names, hierarchy names, and stored canonical synonyms.
- Terms such as branded, descriptive, or fashion-specific names remain unmapped unless an exact approved NBS vocabulary match exists.
- Generic family terms may produce multiple NBS candidates and remain ambiguous.
- No Pantone inference or human evaluator override was applied.
- No editorial labels were assigned.
- No database changes were made.

The next stage should aggregate only approved mapped observations and retain ambiguous/unmapped terms for audit. A mapping review may be needed before declaring positives.

Next stage: Stage 4 — aggregate confirmed SS2024 editorial positive candidates.
