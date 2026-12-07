# Chapter 4 → Part 2 → Stage 4 — SS2026 Vogue presence load

Execution date: 2026-12-04 (America/Los_Angeles)

## Result

- Source rows reviewed: **4,227**
- Final database natural-key rows: **4,052**
- Duplicate natural-key groups aggregated: **172**
- Extra source rows collapsed: **175**
- Final presence IDs: **4,052 unique UUID5 values**
- NBS-to-canonical policy: `iscc_nbs_number → color_canonical.color_id`
- Duplicate policy: `prominence_score = max(source values)`; `occurrences = sum(source values)`
- Audit crosswalk written separately; no source observation was silently dropped.

## Files

- Load file: `stage4output_vogue_ss2026_runway_color_presence_load_20261204.csv`
- Aggregation audit: `stage4output_vogue_ss2026_runway_color_presence_aggregation_audit_20261204.csv`

## Database status

This stage only creates validated load artifacts. No `shows`, `looks`, or `runway_color_presence` rows were inserted.
