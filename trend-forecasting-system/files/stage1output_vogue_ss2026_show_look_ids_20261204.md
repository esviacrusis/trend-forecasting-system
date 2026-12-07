# Stage 1 Output — SS2026 Vogue Show and Look IDs

**Execution structure:** Chapter 4 → Part 2 → Stage 1  
**Execution date:** 2026-12-04  
**Status:** Complete  
**Input:** `files/stage3output_vogue_ss2026_nbs_l2_completed_20261204.csv`  
**Output:** `files/stage1output_vogue_ss2026_show_look_ids_20261204.csv`  
**Crosswalk:** `files/stage1output_vogue_ss2026_show_look_crosswalk_20261204.csv`

## Results

| Measure | Result |
|---|---:|
| Source rows populated | 4,227 |
| Distinct show keys | 19 |
| Distinct look keys | 1,042 |
| Existing SS2026 shows found | 0 |
| Existing SS2026 looks found | 0 |
| Generated show IDs | 19 |
| Generated look IDs | 1,042 |
| Blank show IDs remaining | 0 |
| Blank look IDs remaining | 0 |

## ID policy

IDs were generated deterministically with UUID5 using the URL namespace and these stable names:

```text
show UUID5 name = vogue|show|<show_key_simulated>
look UUID5 name = vogue|look|<look_key_simulated>
```

The source simulated keys remain in the output so the generated IDs can be reproduced and audited. The database was not modified.

## Decision

The SS2026 staged source now contains populated deterministic `show_id` and `look_id` values for downstream load-file construction. The IDs are staging identities and are not yet database records.

## Next stage

```text
Chapter 4 → Part 2 → Stage 2
Validate prominence and observation fields.
```

## Execution record

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part 2 — Vogue SS2026 Runway Staging and Ingestion
Stage: Stage 1 — Resolve deterministic show and look IDs
Status: Complete
Next action: Proceed to Stage 2 after confirmation
```
