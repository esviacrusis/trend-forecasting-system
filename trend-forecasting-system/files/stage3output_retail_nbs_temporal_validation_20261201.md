# Retail Stage 3 Output — NBS Validation and Temporal Rules

**Database action:** Read-only validation; no database changes.

## 1. Decision

Stage 3 is complete. All populated NBS IDs were checked against the 267-row canonical reference. Unresolved source terms remain explicitly unresolved for controlled review; they were not assigned an arbitrary NBS color. The declared SS2025 observation period is carried forward as the validation `Y` role, while the 2026 `scraped_at` value remains collection metadata only.

## 2. Row-level validation

| Status | Rows |
|---|---:|
| `unresolved_source_term` | 134,247 |
| `valid_nbs_mapping` | 47,474 |

- Unique source terms: **3,996**
- Unique terms with valid NBS mapping: **48**
- Invalid populated NBS IDs: **0**

## 3. Temporal role

| Role | Rows |
|---|---:|
| `ss2025_y_validation_declared_period` | 181,721 |

SS2025 validation period: **2025-01-01 through 2025-07-31**. Scrape timestamps from 2026 are retained as collection metadata and are not used to override the declared source period.

## 4. Highest-volume unresolved terms

| Source term | Rows |
|---|---:|
| `Multicolor` | 21,566 |
| `Green` | 6,989 |
| `Blue` | 6,696 |
| `Apricot` | 5,791 |
| `Red` | 5,471 |
| `Pink` | 4,298 |
| `sage` | 3,996 |
| `Hot Pink` | 3,621 |
| `Navy Blue` | 3,387 |
| `Black and White` | 3,373 |
| `Burgundy` | 3,296 |
| `Khaki` | 3,212 |
| `denim` | 2,311 |
| `Yellow` | 2,262 |
| `Orange` | 2,053 |
| `Purple` | 1,980 |
| `Royal Blue` | 1,824 |
| `Brown` | 1,772 |
| `Army Green` | 1,593 |
| `Dusty Pink` | 1,588 |
| `Blue and White` | 1,495 |
| `Grey` | 1,351 |
| `Baby Blue` | 1,248 |
| `blue` | 1,077 |
| `Mint Green` | 1,067 |
| `cream` | 1,050 |
| `pink` | 946 |
| `red` | 839 |
| `Beige` | 782 |
| `Dusty Blue` | 715 |
| `light beige` | 681 |
| `Coffee Brown` | 664 |
| `green` | 629 |
| `Baby Pink` | 626 |
| `Gold` | 620 |
| `Rust Brown` | 559 |
| `Teal Blue` | 550 |
| `beige` | 532 |
| `Medium Wash` | 516 |
| `Champagne` | 509 |
| `Silver` | 506 |
| `Burnt Orange` | 497 |
| `navy` | 483 |
| `Light Wash` | 451 |
| `Red Violet` | 449 |
| `Mauve Purple` | 434 |
| `ivory` | 398 |
| `Dark Grey` | 397 |
| `Ecru` | 384 |
| `Olive Green` | 366 |

## 5. Next action

Proceed to Stage 4 to aggregate product/color evidence and publish the validated dataset. If approved aliases are later provided, rerun Stage 2 with the alias crosswalk and rerun this validation.
