# Stage 1 Output — SS2026 Vogue Show Dates Applied

**Execution structure:** Chapter 4 → Part 2 → Stage 1  
**Execution date:** 2026-12-04  
**Status:** Complete  
**Input:** `files/stage1output_vogue_ss2026_show_look_ids_20261204.csv`  
**Output:** `files/stage1output_vogue_ss2026_show_look_ids_with_show_dates_20261204.csv`

## Results

| Measure | Result |
|---|---:|
| Rows updated | 4,227 |
| Brands assigned dates | 19 |
| Rows with show date | 4,227 |
| Rows without show date | 0 |
| Rows with show city | 4,227 |

## Date policy

The supplied dates are treated as the actual SS2026 presentation/show dates, not article publication dates. The source citations and the user-provided reference date are retained as staging provenance.

## Coverage

- September–October 2025 shows: 17 brands
- June 2025 shows: Jacquemus and The Row
- Date range: 2025-06-24 through 2025-10-06

## Decision

All 19 SS2026 brands now have a populated staged `show_date` and `show_city`. The original source file and database were not modified.

## Next stage

```text
Chapter 4 → Part 2 → Stage 2
Validate prominence and observation fields.
```
