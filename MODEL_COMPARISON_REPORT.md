# Current model comparisons

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

## 13 Corrected R07 feature ablations

Same controlled final Validation third

| Variant | Inputs | AP | Recall | F1 | Cost |
|---|---|---|---|---|---|
| Full | 31 | 0.956325 | 0.905222 | 0.887204 | 462 |
| NoGeo | 22 | 0.956621 | 0.905222 | 0.908738 | 437 |
| NoTemporal | 29 | 0.896239 | 0.899420 | 0.747588 | 678 |
| NoBehavior | 17 | 0.913648 | 0.932302 | 0.723724 | 613 |

![Valid Full31, NoGeo22, NoTemporal29 and corrected NoBehavior17. Earlier 19-feature results are excluded.](frontend/figures/ablation_comparison.png)

Valid Full31, NoGeo22, NoTemporal29 and corrected NoBehavior17. Earlier 19-feature results are excluded.

Checkpoint stopping and local inference timing

| Variant | Best iteration | Recorded fit seconds | 100-row median ms |
|---|---|---|---|
| Full | 886 | 2152.38 | 7.961 |
| NoGeo | 899 | 1499.39 | 6.001 |
| NoTemporal | 756 | 2038.11 | 7.704 |
| NoBehavior | 493 | 834.41 | 6.906 |

NoGeo removes nine authoritative geographical inputs; NoTemporal removes hour/day_of_week; NoBehavior removes all 14 behavioral inputs. NoGeo slightly exceeds Full AP and has lower selected-policy cost in this R07 run. Refitting, interactions and different best iterations mean this is a group comparison, not an isolated causal effect for each feature. NoGeo best iteration 899 reaches the shared 900-estimator limit; convergence beyond that budget was not investigated.

## 14 Operational model selection priorities

The previous operational WP2 Full checkpoint, controlled Full checkpoint, historical predictions and corrected NoBehavior17 are distinct versions. Operational candidates are the four compatible controlled checkpoints, sharing training/stopping membership. The previous deployed Full is retained only as a historical post-freeze Test comparator. It is not substituted for the controlled Full in development selection.

Each candidate fits calibration on its designated block, selects the calibration method on the next, then chooses a threshold on the next. The threshold minimizes 8FN+FP subject to recall >=0.90, breaking ties toward the higher threshold. The later candidate-selection block compares frozen candidate policies. Among candidates with recall >=0.90 there, the rule prefers minimum cost, then fewer features and higher AP. The declared fallback, if no candidate qualifies, prefers highest recall, then minimum cost and fewer features.

Identical candidate-selection population of 43222 transactions

| Candidate | Inputs | AP | Precision | Recall | F1 | Cost |
|---|---|---|---|---|---|---|
| Full | 31 | 0.937765 | 0.8374 | 0.8864 | 0.8612 | 295 |
| NoGeo | 22 | 0.938895 | 0.8265 | 0.8901 | 0.8571 | 291 |
| NoTemporal | 29 | 0.853050 | 0.7482 | 0.7619 | 0.7550 | 590 |
| NoBehavior | 17 | 0.892913 | 0.7239 | 0.8645 | 0.7880 | 386 |

No candidate meets 90% recall on the later selection block. NoGeo is selected by the prespecified fallback: recall 0.8901098901 versus Full 0.8864468864, with cost 291 versus 295 and 22 versus 31 features. Precision and F1 are slightly lower than Full. This is a bounded operational preference, not proof of statistical or universal superiority. The unmet later-development recall target remains a scientific readiness qualification.

The candidate decision, fitted calibration, threshold and preprocessing were frozen before full selected-model Historical Test evaluation. Test results and the five manually reported cases did not drive a switch or retuning.

## 16 Paired uncertainty and temporal robustness

![Candidate policies on the same later development population. The recall target is shown rather than silently treated as met.](frontend/figures/operational_comparison.png)

Candidate policies on the same later development population. The recall target is shown rather than silently treated as met.

NoGeo minus Full paired 95 percent intervals

| Measure | Lower | Upper |
|---|---|---|
| AP | -0.001837 | 0.003902 |
| Recall | -0.015426 | 0.014737 |
| Precision | -0.022637 | 0.000000 |
| F1 | -0.012085 | 0.003758 |
| Cost | -30.525000 | 26.050000 |
| Alert_Rate | -0.000063 | 0.000300 |

The analysis uses 500 paired circular moving-block bootstrap replicates of seven calendar days, seed 42. Both models receive identical resampled blocks. The cost difference point estimate is -4, but its interval spans zero, as do the AP and recall intervals. Selection therefore does not establish a clear statistical advantage. Fewer direct geographical inputs reduce a dependency, but do not prove removal of geographic proxies or improved fairness.

NoGeo chronological selection slices

| Slice | Transactions | Recall | Cost |
|---|---|---|---|
| 1 | 10806 | 0.8689 | 72 |
| 2 | 10806 | 0.9583 | 24 |
| 3 | 10805 | 0.8077 | 92 |
| 4 | 10805 | 0.9191 | 103 |

Slices are descriptive small-sample observations. Resampling captures dependence of fixed predictions on historical temporal blocks; it does not include uncertainty from the full training/search process or establish future distributional stability.

## 20 Comparison with the previous operational release

Same historically observed Test population

| Measure | Previous WP2 Full | Corrective NoGeo |
|---|---|---|
| AP | 0.93651844 | 0.93704339 |
| Precision | 0.83580786 | 0.77368212 |
| Recall | 0.89230769 | 0.91002331 |
| F1 | 0.86313416 | 0.83633248 |
| Brier | 0.00069871355 | 0.00070805707 |
| FN | 231 | 193 |
| FP | 376 | 571 |
| Cost | 2224 | 2115 |
| Alerts | 2290 | 2523 |

The corrective policy detects 38 more positive labels and generates 195 additional false alerts. Hypothetical cost decreases from 2,224 to 2,115, while precision and F1 decrease and Brier slightly increases. AP improves only slightly. These are trade-offs under different fitted checkpoints/calibrators/policies, not evidence that every aspect of the model improved or that geographical removal alone caused the differences.

The former operational Full and controlled Full are different checkpoints and were not mixed in selection. R07 final-third AP values and these Test values refer to different populations. The previous 1,852,394-row parity audit remains historical evidence for the original release; current selected-model parity explicitly covers 259,335 Validation and 555,719 Test predictions, 815,054 total.

Selected-model Test confidence intervals

| Metric | Lower 95 | Upper 95 |
|---|---|---|
| AP | 0.922096 | 0.947979 |
| Precision | 0.741594 | 0.797011 |
| Recall | 0.88817 | 0.92757 |
| F1 | 0.814973 | 0.853084 |
| Cost | 1752.88 | 2518.1 |
| Brier | 0.000560794 | 0.00086701 |

Intervals use 200 circular seven-day block bootstrap replicates, seed 42, with fixed model/calibration/threshold. Block resampling can change transaction volume while keeping calendar-block exposure paired; these are descriptive historical uncertainty intervals, not a prospective performance warranty.

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.
