# Results analysis

| Outcome | Training mean MAE | Province mean MAE | Best flat learned MAE | Original gate MAE | Nested gate MAE |
|---|---:|---:|---:|---:|---:|
| Houses damaged | 0.941 | 0.929 | 1.048 (XGBoost) | 1.454 | 1.416 |
| Fatalities | 0.440 | 0.430 | 0.407 (random forest) | 0.412 | 0.417 |

MAE is on log1p counts. The corrected gate does not improve on the best comparison. Its corresponding RMSE is 1.700 for houses and 0.583 for fatalities. Its pooled R² is −1.587 and −0.051. Four events cannot support strong inference about ranking models. The repository's row-wise permutation p-values do not account for shared event structure and are excluded from the interpretation.

The original gate's pooled exploratory interval coverage was 27/30 for houses and 26/30 for deaths, with mean log widths of 4.999 and 2.241. After correcting gate cross-fitting these were 26/30 for both outcomes with widths 5.123 and 2.235. Neither analysis isolates calibration residuals from all models exposed to the test event.

Disjoint fitting, calibration and test events with Ridge generated unbounded nominal 90% intervals in 9 of 12 allocations per outcome. The only finite allocations calibrated on the 11 rows from 2022. For the 2025 test, they covered 3/7 house counts and 6/7 fatality counts, with log widths of 4.470 and 4.530. Row-level order statistics here are a sensitivity check. One exchangeable calibration event would require an infinite radius at 90%, and the four observed events do not establish exchangeability.

The fixed Ridge MAE for houses went from 0.817 under random row splits to 1.489 under event holdout and 1.385 under forward holdout. For deaths these values were 0.440, 0.819 and 0.753. District-grouped Ridge MAE was 0.789 and 0.446. That design can share event information across folds. Forward holdout assesses 22 rows from three events, so direct comparisons with random splits also reflect differences in test composition.
