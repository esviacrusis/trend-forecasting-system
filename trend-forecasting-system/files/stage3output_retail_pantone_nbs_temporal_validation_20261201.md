# Retail Stage 3 Output — Pantone-Assisted NBS Validation

**Database action:** Read-only validation; no database changes.

## Decision

The Pantone-assisted Stage 2 crosswalk was validated against the 267-row NBS canonical reference. A single valid NBS candidate is accepted; multiple candidates remain ambiguous; manual/no-match terms remain unresolved.

- Unique input terms: **3,777**
- Retail rows represented: **134,247**
- Declared observation period: **2025-01-01 through 2025-07-31**

## Validation status

| Status | Terms |
|---|---:|
| `accepted_single_nbs_candidate` | 845 |
| `ambiguous_multiple_nbs_candidates` | 2,855 |
| `manual_nbs_review_required` | 32 |
| `no_single_nbs_match` | 45 |

## Rules

- Accepted mappings have one valid NBS ID and can flow into the next aggregate stage.
- Multiple NBS candidates are not assigned to a single color.
- Pantone is retained as mapping evidence, not as the canonical key.
- The original source term and Pantone review text remain preserved.

## Next step

Rerun Stage 4 aggregation using only `accepted_single_nbs_candidate` terms. Keep ambiguous, manual-review, and no-match terms in the unresolved audit output.
