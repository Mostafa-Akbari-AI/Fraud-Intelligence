# Fraud Intelligence Ablation Correction Report

WP3.1 v2 | 13 December 2026

## 8 Behavioral definition and correction

Mostafa’s BEHAVIORAL_FEATURES contains 14 inputs. Earlier R07 derived its drop list from WP2 Full minus WP2 NoBehavior schemas, removing only the 12 per-card features. This incorrectly retained two group-history ratios under a broad NoBehavior label. The corrected grouping comes directly from WP1, not a difference between previously saved schemas.

Removed from the corrected NoBehavior variant

| Per-card history removed | Group history also removed |
|---|---|
| seconds_since_previous | amt_to_category_ratio |
| tx_count_prev_1h | amt_to_job_ratio |
| tx_count_prev_24h |  |
| tx_count_prev_7d |  |
| amt_mean_prev_30d |  |
| amt_deviation_prev_30d |  |
| amt_ratio_prev_30d |  |
| amt_count_prev_30d |  |
| amt_std_prev_30d |  |
| amt_zscore_prev_30d |  |
| amt_median_prev_30d |  |
| amount_vs_card_median |  |

amt_to_category_ratio and amt_to_job_ratio divide the current amount by strictly earlier expanding category/job mean amounts. They use global group history, not only the current card. They are behavioral under WP1 and must be excluded. NoBehavior17 retains merchant, category, amt, gender, city, state, lat, long, city_pop, job, merch_lat, merch_long, zip_category, hour, day_of_week, distance_km and age.

The superseded 19-feature checkpoint/results are retained only in separate historical audit records and original archives. They are not active registry entries or official current R06/R07 competitors. Existing numerical results were not relabelled as a 17-feature study.

## 11 Models preprocessing and reuse validation

Shared controlled XGBoost settings

| Parameter | Recorded setting |
|---|---|
| n_estimators | 900 |
| learning_rate | 0.02325951592241212 |
| max_depth | 7 |
| min_child_weight | 6 |
| subsample | 0.6739417822102108 |
| colsample_bytree | 0.9878338511058234 |
| reg_alpha | 0.7510418138777541 |
| reg_lambda | 5.727904470799623 |
| gamma | 4.474136752138244 |
| scale_pos_weight | 172.8170241286863 |
| random_state | 42 |
| objective | binary:logistic |
| eval_metric | aucpr |
| early_stopping_rounds | 60 |
| tree_method | hist |
| n_jobs | 4 |

All controlled conditions use common seed, hyperparameters, class weighting, objective, stopping rounds and stopping population; best iterations may differ. The corrected NoBehavior17 fitted a new median/constant-imputation/one-hot sparse pipeline. Full, NoGeo and NoTemporal passed exact data/membership/stopping fingerprints, feature order/types, parameters, package versions, training-code hash, model/preprocessor hashes and full Validation prediction replay before reuse.

Only NoBehavior17 was retrained, in 834.41 seconds, best iteration 493. No new Optuna search or additional resampling study was performed. The prior approved M04 exclusion remains in force. Historical training times for reused models are retained as source records, not standardized new timing measurements. Current native inference timings were measured under a shared local CPU procedure.

The selected NoGeo has 22 inputs expanded to 1225 columns. Sparse-zero-as-absent behavior and unknown-category handling are preserved exactly as fitted. Native and portable Validation/Test predictions agree exactly; numerical parity is not classification accuracy.

## 12 Corrected R06 innovation experiments

Behavioral feature group and decision policy

| Condition | Inputs | AP | Precision | Recall | F1 | Cost |
|---|---|---|---|---|---|---|
| Full31 fixed 0.5 | 31 | 0.956325 | 0.7555 | 0.9381 | 0.8369 | 413 |
| Full31 cost selected | 31 | 0.956325 | 0.8699 | 0.9052 | 0.8872 | 462 |
| Base17 fixed 0.5 | 17 | 0.913648 | 0.3180 | 0.9652 | 0.4784 | 1214 |
| Base17 cost selected | 17 | 0.913648 | 0.5914 | 0.9323 | 0.7237 | 613 |

Related scientific figure: figures/innovation_comparison.png (included in scientific documentation ZIP).

Base17 contains no WP1 behavioral inputs. Base plus all 14 behavioral inputs is Full31. R06 uses raw-score fixed 0.5 or the original middle-third empirical cost selection; these are separate from the operational calibrated policy. Base cost falls from 1,214 to 613, but Full cost rises from 413 to 462 on the final third. The report retains this mixed outcome rather than claiming universal improvement.

The implemented contribution is a documented integration and empirical analysis of established methods, not invention of boosting, Platt scaling or SHAP. Costs are hypothetical error units; no verified financial savings are asserted.

## 13 Corrected R07 feature ablations

Same controlled final Validation third

| Variant | Inputs | AP | Recall | F1 | Cost |
|---|---|---|---|---|---|
| Full | 31 | 0.956325 | 0.905222 | 0.887204 | 462 |
| NoGeo | 22 | 0.956621 | 0.905222 | 0.908738 | 437 |
| NoTemporal | 29 | 0.896239 | 0.899420 | 0.747588 | 678 |
| NoBehavior | 17 | 0.913648 | 0.932302 | 0.723724 | 613 |

Related scientific figure: figures/ablation_comparison.png (included in scientific documentation ZIP).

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

Related scientific figure: figures/operational_comparison.png (included in scientific documentation ZIP).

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

Original19 artifacts remain only in the separate historical audit.
