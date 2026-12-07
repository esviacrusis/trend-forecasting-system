# Platform Color Signal Stage 0 Output — Scope and Controls

**Completed:** 2026-12-01 19:25:42 PST  
**Scope:** Instagram and Twitter/X social signals for SS2025 feature construction  
**Database action:** None; Stage 0 policy confirmation only

## 1. Scope decision

The platform signal layer will provide pre-forecast input features for the Spring/Summer 2025 experiment.

Approved input window:

```text
2024-08-01 through 2024-11-30
```

The window is inclusive of August 1 and excludes December 1 onward by using:

```sql
created_at >= DATE '2024-08-01'
AND created_at < DATE '2024-12-01'
```

## 2. Approved platforms

```text
Instagram
Twitter/X
```

Platform identity must be represented by the existing `platform_id` foreign key and normalized platform reference data.

## 3. NBS color policy

- `color_id` remains the relational key.
- `color_canonical` is the authoritative 267-color NBS reference.
- Every populated color ID must exist in `color_canonical`.
- NBS numbers must not be inserted directly into `color_id`.
- NBS number and hierarchy fields are obtained through the canonical reference.
- Mapping status, confidence, mapping version, and reference version should be retained where available.
- Invalid or unmapped color IDs must not be silently aggregated as canonical colors.

## 4. Run-lineage policy

Every `platform_color_signal` row must contain a valid registered `run_id`.

The run record must identify:

```text
pipeline name
source tables
platform scope
input window
NBS reference version
mapping version
metric configuration version
```

Manual/development execution may use automatic run creation. A controlled rerun may supply an existing registered UUID. Production execution should receive an approved UUID from orchestration.

## 5. Leakage policy

Social signals in the August–November 2024 window are input features `X`.

Editorial and retail observations from January 1–July 31, 2025 are post-forecast validation outcomes `Y`. They must not be incorporated into this platform signal layer or the same SS2025 feature build.

## 6. Stage 0 exit criteria

| Check | Result |
|---|---|
| SS2025 target defined | Pass |
| Input window defined | Pass: 2024-08-01 through 2024-11-30 |
| Platforms defined | Pass: Instagram and Twitter/X |
| NBS reference defined | Pass: `color_canonical`, 267 records |
| Relational key defined | Pass: `color_id` |
| Run-lineage requirement defined | Pass: registered `run_id` |
| Editorial/retail leakage policy defined | Pass: outcome `Y`, excluded from input `X` |
| Database changes performed | No |

## Stage 0 decision

Proceed to **Stage 1 — profile the social source tables and NBS/reference tables**. Stage 1 remains read-only and must confirm source coverage and join quality before the signal builder is revised or executed.
