# Stage 0 Output — SS2025 Editorial Ground Truth Scope and Label Policy

## Execution status

    stage: 0
    status: complete
    executed_at: 2026-11-30
    database_written: no

## 1. Approved source

Primary reference:

    /Users/eric/Downloads/Editorial_Trending_Colors_2023_2025_REVISED.xlsx

Worksheet:

    Trending_Colors_by_Season

Superseded source:

    editorial_ground_truth_ingest.csv

The superseded CSV-based Stage 0 and Stage 1 artifacts are retained for audit history only and are not combined with this workbook.

## 2. Approved scope

Selection rule:

    Year = 2025
    Season = Spring

Observed workbook results:

    populated article rows in workbook: 49
    selected SS2025 article rows: 6
    unique SS2025 article URLs: 6
    Date Verified = yes: 5
    Date Verified = no: 1
    publication-date range: 2025-01-29 through 2025-02-23

2025 Fall rows are excluded from the SS2025 cohort. The workbook's season field is the initial filter, but article title and URL remain subject to Stage 4 cohort validation.

## 3. Evidence policy

The workbook is an article-level evidence source. It provides:

    Magazine
    Publish Date
    Date Verified
    Trending Colours Named
    Article Title
    URL

The original article wording, title, publication, date, verification status, and URL must be preserved as evidence lineage.

The one row marked `Date Verified = no` remains in staging for review. It is not treated as confirmed evidence at Stage 0.

## 4. NBS policy

Authoritative standard:

    267-color ISCC-NBS reference

Reference version:

    NBS-SP-440

Rules:

- Article colors are text terms, not measured visual colors.
- Compare normalized terms with `color_canonical.canonical_name` and approved aliases.
- Generate candidate NBS matches before assigning an NBS ID.
- Do not assign an NBS ID from textual similarity alone.
- Preserve the original term as `source_color_text`.
- Use `iscc_nbs_number` as the authoritative NBS key when mapping is approved.

Allowed mapping statuses:

    mapped_exact
    mapped_alias
    ambiguous
    unmapped
    not_reviewed

Ambiguous and unmapped terms remain evidence records but are excluded from authoritative NBS aggregation.

## 5. Label policy

The workbook does not provide a final `editorial_label`. Labels must be derived only after evidence review, NBS mapping, temporal validation, and feature linkage.

Candidate positive:

    editorial_label = 1

Only when confirmed, in-window article evidence supports the mapped NBS color.

Candidate negative:

    editorial_label = 0

Only when the outcome window was adequately observed and no qualifying evidence was found.

Insufficient, ambiguous, unmapped, or unverified evidence remains provisional and must not be forced into a final binary label.

## 6. Temporal policy

The workbook does not contain an explicit forecast cutoff or outcome-window start/end fields.

Therefore:

- no cutoff date is inferred in Stage 0;
- no outcome-window dates are invented;
- article dates remain source evidence;
- temporal eligibility must be confirmed before final label assignment and ingestion.

## 7. Stage 0 exit criteria

| Check | Result |
|---|---|
| Revised workbook identified as primary source | Pass |
| Correct worksheet identified | Pass |
| SS2025 filter defined | Pass: 2025 + Spring |
| Selected article count established | Pass: 6 |
| Unique URL count established | Pass: 6 |
| Verification status reviewed | Pass: 5 yes, 1 no |
| NBS reference and version identified | Pass: 267 colors, NBS-SP-440 |
| Text-only limitation documented | Pass |
| Candidate mapping statuses defined | Pass |
| Forecast cutoff documented | Pending confirmation |
| Outcome window documented | Pending confirmation |
| Database ingestion performed | No |

## Stage 0 decision

Proceed to Stage 1 using only the six rows where `Year = 2025` and `Season = Spring`. Preserve the unverified article for review, do not combine the superseded CSV artifacts, and do not assign final labels or authoritative NBS mappings before the later staging stages are complete.
