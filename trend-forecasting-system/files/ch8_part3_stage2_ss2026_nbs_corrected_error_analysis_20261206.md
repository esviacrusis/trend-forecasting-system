# Chapter 8 → Part 3 → Stage 2 — SS2026 NBS-Corrected Error Analysis and Interpretation

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — descriptive validation interpretation  
**Execution type:** Read-only error and coverage analysis  
**Database writes:** None  
**Model retraining:** None  
**Threshold changes:** None

## 1. Evaluation basis

This stage uses the corrected canonical-NBS metric set:

```text
files/ch8_part2_stage3_ss2026_editorial_nbs_metric_eligible_20261206.csv
```

The evaluation contains 63 eligible canonical NBS color groups: 21 editorial positives and 42 editorial negatives. The frozen Random Forest predicted all 63 rows as negative at the existing threshold of `0.50`.

## 2. Error summary

| Error type | Count |
|---|---:|
| True negatives | 42 |
| False positives | 0 |
| False negatives | 21 |
| True positives | 0 |
| Total evaluated | 63 |

There were no false positives because the model produced no positive binary predictions. The principal error is the 21 false negatives: editorial-positive colors that received probabilities below `0.50`.

## 3. False-negative colors

The following editorial-positive canonical NBS groups were missed at the current threshold. They are listed in descending model probability.

| NBS # | Canonical NBS color | Probability | Editorial source term |
|---:|---|---:|---|
| 263 | White | 0.451514 | White |
| 33 | Brownish pink | 0.295733 | Khaki |
| 237 | Strong reddish purple | 0.266495 | Plum |
| 207 | Strong violet | 0.191595 | Grape |
| 13 | Deep red | 0.170173 | Burgundy |
| 134 | Very light yellowish green | 0.152439 | Mint |
| 98 | Brilliant greenish yellow | 0.140889 | Pale Yellow |
| 242 | Dark reddish purple | 0.121134 | Eggplant |
| 140 | Brilliant green | 0.106463 | Emerald |
| 68 | Strong orange yellow | 0.105786 | Marigold |
| 248 | Deep purplish pink | 0.105786 | Magenta |
| 75 | Deep yellowish brown | 0.093693 | Espresso |
| 83 | Brilliant yellow | 0.090956 | Mustard |
| 171 | Very light greenish blue | 0.086426 | Sky Blue |
| 120 | Moderate yellow green | 0.079689 | Moss |
| 74 | Strong yellowish brown | 0.065861 | Brown |
| 84 | Strong yellow | 0.065861 | Gold |
| 172 | Light greenish blue | 0.059670 | Turquoise |
| 100 | Deep greenish yellow | 0.059654 | Olive |
| 121 | Pale yellow green | 0.059331 | Oatmeal |
| 39 | Grayish reddish orange | 0.055099 | Clay |

## 4. Signal-coverage interpretation

The frozen SS2026 feature run is structurally valid and NBS-complete, but it has important coverage limitations:

| Feature coverage finding | Result |
|---|---:|
| Feature rows | 236 |
| Instagram engagement NULLs | 2 |
| Google Trends average index NULLs | 224 |
| Adoption curve = `unknown` | 161 |
| Runway feature rows with NBS mapping | 236 / 236 |

The available stage outputs do not contain a row-level decomposition of runway, social, and Google Trends inputs for each of the 21 false negatives. Therefore, this stage cannot attribute each individual error to one specific signal. It can establish the broader risk: sparse Google Trends coverage and many unknown adoption curves may limit the model’s ability to rank editorial-positive colors.

## 5. Leakage check

The evaluation uses frozen pre-forecast model probabilities and post-forecast editorial labels. Editorial outcome fields were not added to the SS2026 feature vector for this evaluation. No evidence of editorial-label leakage was identified in this read-only check.

## 6. Interpretation and decision

The model’s accuracy of 66.67% is equal to the majority-negative baseline because the eligible set contains 42 negatives and the model predicted every row negative. The model therefore did not demonstrate useful positive-class binary forecasting at the `0.50` threshold.

The ranking results from Stage 1 remain descriptive: Top-7 precision was 57.14% and Top-10 precision was 50.00%, while ROC-AUC was 0.494898. These results do not justify changing the threshold, retraining the model, or declaring deployment readiness.

## 7. Validation status

The SS2026 editorial forecast is suitable for **descriptive post-forecast review only**. It is not approved as a validated production classifier. The corrected NBS linkage and all limitations must remain in the Chapter 8 audit trail.

Proceed to the next approved Chapter 8 stage for comparison with the preserved proxy baseline or formal validation sign-off. No database update is required for this stage.
