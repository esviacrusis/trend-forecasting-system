# Retail Stage 2 Output — Normalization and NBS Mapping

**Mapping policy:** exact normalized matches to the 267-row `color_canonical` NBS reference only. No ambiguous retailer terms were forced into an NBS color.

The reference contained all **267 NBS records**, with NBS numbers 1–267.

- Input rows: **181,721**
- Unique source terms: **3,996**
- Unique terms mapped exactly: **48**
- Unique terms without exact canonical match: **3,948**

## Row-level status

| Status | Rows |
|---|---:|
| `mapped_exact` | 47,474 |
| `unmapped_source_term` | 134,247 |

## Interpretation

Normalization preserves the raw `source_color_text`. Exact matches receive the authoritative NBS number and hierarchy fields. Terms such as broad families, compounds, retailer-specific shades, and multi-color descriptions remain unmapped for controlled review in Stage 3.
