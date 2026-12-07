# Chapter 4 → Part 2 → Stage 5 — SS2026 Vogue pre-ingestion validation

Execution date: 2026-12-04 (America/Los_Angeles)

## Overall status: **PASS**

This is an offline load-file validation. No database target rows were inserted or updated.

## Counts

- Shows: **19**
- Looks: **1,042**
- Runway color presence: **4,052**
- Canonical NBS reference rows: **267**
- Feature scope: **Spring 2026 / SS2026**
- Registered run UUID: `f412fc8b-1843-438a-8700-6b532689d16a`

## Checks passed

- Required load columns are present.
- Show, look, and presence IDs are valid UUIDs.
- Show and look natural keys are unique.
- Presence natural keys and presence IDs are unique.
- All look and presence foreign-key references resolve within the staged files.
- All presence NBS numbers resolve to the 267-row canonical reference and match numeric color_id.
- Prominence scores are numeric and within [0, 1].
- All required run UUIDs match the registered SS2026 Vogue run.
- All fashion-week enrichment rows have metadata and provenance.

## Failures

None.

## Warnings and deferred live checks

- Live database checks for existing UUIDs, foreign-key constraints, and the registered `runs` row require database connectivity.
- The configured RDS hostname was not resolvable during this execution, so Stage 6 ingestion remains unauthorized.

## Decision

Offline Stage 5 checks passed. Final authorization remains conditional on the live database connectivity check. The next action is to restore connectivity, rerun the live checks, and then authorize Stage 6.
