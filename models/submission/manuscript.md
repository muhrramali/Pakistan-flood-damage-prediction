# District-Level Flood Damage Prediction in Pakistan with Hierarchical Models and Conformal Intervals

Muhrram Ali and Sumayyea Salahuddin

## Abstract

District-level flood impact estimates can inform post-event assessment when direct reports are incomplete. We evaluated models for damaged houses and fatalities using 30 district–event records from four Pakistan floods between 2010 and 2025. Leave-one-event-out validation compared a two-level regression with event and district components against simple baselines and flat regressors. On log-transformed counts, the nested two-level model had mean absolute errors of 1.416 for damaged houses and 0.417 for fatalities. The corresponding best baseline errors were 0.929 for the province mean and 0.407 for random forest. When fitting, calibration and testing used disjoint events, district-pooled nominal 90% intervals were unbounded in nine of twelve allocations per outcome. The results support retrospective benchmarking and show how limited event coverage constrains uncertainty estimation.

**Keywords** flood impact, Pakistan, event holdout, predictive uncertainty, district counts

## 1. Introduction

Pakistan's 2022 Post-Disaster Needs Assessment reported severe housing damage and distinguished direct damage from economic losses [1]. District estimates can help characterize the distribution of impacts that national totals obscure. Flood damage assessment remains sensitive to outcome definition, spatial scale and validation design [2]. In this study we ask whether two-stage regression improves retrospective district estimates and whether uncertainty estimates remain informative when entire events are reserved for evaluation.

## 2. Materials and Methods

The compiled district data include 30 observations across 21 province–district pairs and four event years. There are eight observations for 2010, four for 2011, eleven for 2022 and seven for 2025. Fifteen districts appear once. Damaged houses range from 779 to 120,000 and fatalities range from 12 to 210. The models fit log(1 + count) for each outcome. Broad source labels identify assessment and situation-report families. Row-level source tables and harmonized reporting cutoffs were unavailable. Outcome counts should be interpreted as recorded in the compilation.

The main model uses event-level Ridge estimates of the training event medians and district-level Ridge estimates of deviations from those medians. Administrative predictors include affected-district totals, coordinates and smoothed district and province deviations. Hazard predictors include rainfall anomaly, flooded area and flood category. Smoothed encodings default to zero for unseen groups. A fitted gate combines the two branch predictions. In the nested variant each event model is refitted inside the corresponding inner fold, and gate and shrinkage fitting use the corresponding branch-specific predictions. We compare mean baselines, the branch models and a set of flat regression models using identical outer event splits. Predictor timing makes this a retrospective estimation task.

For a sensitivity analysis we used a fixed standardized Ridge model and a training mean under random row, district-grouped, event-grouped and chronological holdouts. The Ridge predictors were coordinates, rainfall anomaly, log flooded area and log number of calamity-hit districts. Forward splits trained on all earlier observations. Metrics summarize held-out predictions, with pooled mean absolute error (MAE) computed on the transformed target. Each fold's districts share event characteristics, so row-wise inferential comparisons were excluded.

The original interval calculation pools residuals from other outer folds. Some of those models had access to the current test event outcomes. We report the resulting coverage as descriptive. The disjoint calibration diagnostic fits Ridge on two events, uses one calibration event and tests on the remaining event. We evaluate all twelve ordered allocations. For m calibration rows we use rank ceil(0.90(m + 1)) of the absolute residuals, with infinite radius when that rank exceeds m [3]. Correlation within events limits the usual exchangeability interpretation for rows.

## 3. Results

| Model | Houses MAE | Fatalities MAE |
|---|---:|---:|
| Training mean | 0.941 | 0.440 |
| Province mean | 0.929 | 0.430 |
| Random forest | 1.111 | 0.407 |
| XGBoost | 1.048 | 0.483 |
| Original gated model | 1.454 | 0.412 |
| Nested gated model | 1.416 | 0.417 |

The nested gate had root mean squared errors of 1.700 for houses and 0.583 for fatalities. For houses, fixed Ridge MAE rose from 0.817 under random row holdout to 1.489 under event holdout. For fatalities, it rose from 0.440 to 0.819. Forward holdout gave Ridge MAE of 1.385 and 0.753, with corresponding mean-baseline errors of 0.930 and 0.373. Forward holdout used 22 test rows across three events. District-grouped Ridge MAE was 0.789 and 0.446. District groups can still share events across folds.

Exploratory pooled coverage for the original gated model was 27/30 for houses and 26/30 for fatalities, with mean transformed widths of 4.999 and 2.241. The nested gate reached 26/30 on both outcomes with widths 5.123 and 2.235. In the disjoint-event analysis, only splits calibrated on the 11 rows from 2022 yielded finite intervals. Against 2025, the finite intervals covered 3/7 house counts and 6/7 fatality counts. Their transformed widths were 4.470 and 4.530.

## 4. Discussion

The simple province baseline yielded the lowest house MAE on these folds. Random forest had slightly lower fatality MAE than the nested gate. Given four events, these rankings describe the compiled sample. Differences across validation designs indicate sensitivity to how the training and test sets share events. Prospective application would require a documented time at which predictors become available. District-level generalization also depends on location coverage and consistent event reporting.

The disjoint diagnostic avoids training on either calibration or test outcomes. Its district-pooled scores still share a single event. With one exchangeable calibration event the event-level order statistic requires infinite radius for 90% coverage. The empirical district-level results offer evidence about these held-out events, with substantial uncertainty about future events. Additional independently observed floods and documented district-level exposure would permit stronger transfer and calibration tests.

## 5. Conclusion

On these 30 district–event records the nested two-level regression did not improve on the strongest simple or flat comparisons. The calibration sensitivity analysis shows that apparent pooled coverage can coexist with poor event-specific coverage and uninformative intervals. The present benchmark quantifies the limits of retrospective estimation from a small compilation and provides an auditable basis for expansion once additional events and source records become available.

## References

[1] Pakistan Floods 2022: Post-Disaster Needs Assessment, 2022. https://www.undp.org/pakistan/publications/pakistan-floods-2022-post-disaster-needs-assessment-pdna

[2] B. Merz, H. Kreibich, R. Schwarze, and A. Thieken, “Review article: Assessment of economic flood damage,” Natural Hazards and Earth System Sciences, vol. 10, pp. 1697–1724, 2010. https://doi.org/10.5194/nhess-10-1697-2010

[3] A. N. Angelopoulos and S. Bates, “A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification,” arXiv:2107.07511, revised 2022. https://arxiv.org/abs/2107.07511
