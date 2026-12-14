# Fraud Intelligence

## Explainable machine learning for synthetic transaction fraud detection and risk aware decision support

iWISE 2026, AI and Web Programming Challenge 13. Team: Mostafa, Raha, Radmehr, Avisa. WP3.1  v2, 13 December 2026.

Evidence registry: [source artifacts](docs/science_evidence/EVIDENCE_REGISTRY.json). Quantitative claims: [registry](SCIENTIFIC_CLAIMS_REGISTRY.csv).

## 1 Abstract and corrective objectives

Fraud Intelligence is a local explainable fraud-review prototype built on a synthetic transaction benchmark. WP3.1 corrects an incomplete behavioral ablation, re-evaluates controlled experiments, reconsiders the operational model and verifies raw-input inference across the application. Mostafa’s authoritative pipeline defines 31 inputs and 14 behavioral features. The corrected NoBehavior model removes all 14 and uses exactly 17 inputs. Only that affected classifier was trained; three compatible checkpoints were reused after dataset, schema, preprocessing, code and prediction checks.

The prespecified development workflow selected XGBoost NoGeo with 22 inputs, independently fitted Platt calibration and q >= 0.085576720055864877. No candidate attained the 90% recall target on the later candidate-selection population: NoGeo had the highest recall, 89.01%, and was selected using the declared fallback. Its cost and AP advantages over Full were small and their paired confidence intervals include zero. After freezing the selection, historical Test AP was 0.9370433883, precision 0.773682, recall 0.910023 and F1 0.836332. Counts were TN=553003, FP=571, FN=193, TP=1952.

The five user-reported fraud-labelled cases expose the difference between complete causal history and cold or partial context. All 31 features reproduced the prepared vectors when relevant genuine prior history was supplied. One small-amount fraud remains a genuine historical false negative under complete context. Literal scientific-notation card strings are rejected; expanded rounded strings can lose card identity. Exact reproduction of the original user run remains qualified by unavailable API payloads and database context.

Avisa’s frontend foundation, navigation and styles remain intact. Changes concern actual model binding, scientific information, context warnings and safe handling of history from another release. Local correctness and benchmark performance do not establish bank production readiness or real-world probability guarantees.

Keywords: synthetic transaction fraud; causal feature history; corrected ablation; XGBoost; calibration; cost-sensitive review; TreeSHAP; reproducibility.

## 2 Introduction and published foundations

Financial fraud detection is a rare-event task with asymmetric review costs. Accuracy alone can obscure missed fraud: the all-negative arithmetic comparator reaches 99.614014% on this historical Test population. The relevant questions concern ranking, fraud capture, false alerts, calibration and review capacity. Published realistic fraud modelling [1], imbalanced learning [2] and transaction aggregation [3] motivate the evaluation boundaries and historical context used here.

Random forests [4], gradient boosting [5], XGBoost [6], LightGBM [7] and CatBoost [8] are established methods. Earlier WP2 research compared model families, but incomplete historical artifacts and inconsistent LR/RF evidence versions prevent treating every original aggregate as independently reproduced. The corrective operational comparison uses four compatible controlled XGBoost checkpoints on identical development populations; it does not rerun every historical model or Optuna [17].

Precision-recall evaluation [9] motivates average precision. Platt scaling [10], calibration comparisons [11] and monotone score transformations [12] motivate evaluating identity, sigmoid and isotonic candidates. Cost-sensitive learning [13] supplies the conceptual framework for hypothetical 8FN+FP units. SHAP [14] and exact tree explanations [15] describe model attribution; financial explainability literature [16] does not establish real-bank validation for this system.

Questions are tied to actual experiments: What does removing all 14 WP1 behavioral inputs change? How do valid feature-group variants compare? Which calibrated policy balances recall and cost under the declared development rule? When do offline and live features agree, and what changes when history is unavailable? These questions organize both historical and corrective work; no claim is made that every original hypothesis was prospectively registered.

## 3 Dataset provenance and verified populations

The supplied WP1 v1.1 export derives from the kartik2112 Kaggle fraud-detection listing and is associated with Sparkov synthetic generation [18,19]. Exact local prepared files are identified by their source manifests and SHA-256 inventories. An upstream revision, generator seed/commit and original CSV hashes were not supplied. The Kaggle URL/title were verified during the previous documentation phase, but its licence body was unavailable; WP1’s CC0 statement remains independently unconfirmed. The generator’s MIT licence does not establish downstream dataset rights.

Table 1. Canonical chronological prepared populations

| Split | Rows | Fraud | Legitimate |
|---|---|---|---|
| Train | 1,037,340 | 5,968 | 1,031,372 |
| Validation | 259,335 | 1,538 | 257,797 |
| Historical Test | 555,719 | 2,145 | 553,574 |

Original raw fraudTrain.csv has 1,296,675 rows and 7,506 positive labels; fraudTest.csv has 555,719 rows and 2,145 positives. Raw CSVs were not available for a fresh raw-data audit. Prepared metadata and labels support the current population checks. No independent compatible chronological population beyond the supplied splits was identified in these artifacts.

![Figure 1](frontend/figures/dataset_split.png)

Figure 1. Unchanged descriptive counts from the canonical WP1 snapshot; these are populations, not model scores.

Card overlap is substantial: the source audit reports 908 shared cards and approximately 99.97% known-card Test transactions. Sixteen Test-only cards have 163 records, all labelled fraud. Such simulator/cohort artifacts limit claims about unseen customers and future financial use.

## 4 Data quality and exploratory evidence

Original WP1 audit records report zero raw missing cells and exact duplicate rows, plus one ordering inversion addressed by chronological sorting. Engineered structural missingness is expected at cold start: 9,182 / 173 / 147 cells in prepared Train / Validation / Test. These source audit counts are distinguished from new corrective computations. Identifiers remain grouping/identity keys rather than model inputs; unix_time is excluded, and timestamps use dataset-naive wall-clock semantics.

![Figure 2](frontend/figures/eda_class_distribution.png)

Figure 2. Prepared Train class distribution; vertical scale is logarithmic. Source: previously verified WP1 aggregate.

![Figure 3](frontend/figures/eda_amount_distribution.png)

Figure 3. Actual prepared Train amount distributions, normalized within class. Logarithmic amount axis; dataset units do not establish financial-loss savings.

## 5 Temporal category and geographic patterns

The descriptive figures use frozen prepared Train columns and labels. Hourly/category prevalence is not a causal explanation, prospective forecast or fairness certification. Registered-location distance is not observed travel or live GPS. No new classifier selection is performed using these descriptive plots.

![Figure 4](frontend/figures/eda_hourly_fraud.png)

Figure 4. Prepared Train positive-label prevalence by hour; no automatic timezone conversion is inferred.

![Figure 5](frontend/figures/eda_category_fraud.png)

Figure 5. Prepared Train category prevalence; denominators and original aggregate evidence remain available in the prior source package.

## 6 Original feature schema part one

Table 2. Authoritative WP1 order and final operational inclusion

| # | Feature | Data type | Group | NoGeo uses |
|---|---|---|---|---|
| 1 | merchant | object | Base | Yes |
| 2 | category | object | Base | Yes |
| 3 | amt | float64 | Base | Yes |
| 4 | gender | object | Base | Yes |
| 5 | city | object | Geographic | No |
| 6 | state | object | Geographic | No |
| 7 | lat | float64 | Geographic | No |
| 8 | long | float64 | Geographic | No |
| 9 | city_pop | int64 | Geographic | No |
| 10 | job | object | Base | Yes |
| 11 | merch_lat | float64 | Geographic | No |
| 12 | merch_long | float64 | Geographic | No |
| 13 | seconds_since_previous | float64 | Card history | Yes |
| 14 | tx_count_prev_1h | int64 | Card history | Yes |
| 15 | tx_count_prev_24h | int64 | Card history | Yes |
| 16 | tx_count_prev_7d | int64 | Card history | Yes |

The feature dictionary workbook supplies equations, inputs, missing-history behavior and source provenance for all 31 engineered inputs. The raw transaction schema contains 17 fields; fitted NoGeo selects 22 engineered inputs. Counts refer to distinct contracts. Numeric medians and categorical vocabularies are saved fitted artifacts; no values are learned from a live submitted transaction.

## 7 Original feature schema part two

Table 3. Authoritative WP1 order and final operational inclusion

| # | Feature | Data type | Group | NoGeo uses |
|---|---|---|---|---|
| 17 | amt_mean_prev_30d | float64 | Card history | Yes |
| 18 | amt_deviation_prev_30d | float64 | Card history | Yes |
| 19 | amt_ratio_prev_30d | float64 | Card history | Yes |
| 20 | amt_count_prev_30d | float64 | Card history | Yes |
| 21 | amt_std_prev_30d | float64 | Card history | Yes |
| 22 | amt_zscore_prev_30d | float64 | Card history | Yes |
| 23 | amt_median_prev_30d | float64 | Card history | Yes |
| 24 | amount_vs_card_median | float64 | Card history | Yes |
| 25 | zip_category | object | Geographic | No |
| 26 | amt_to_category_ratio | float64 | Group history | Yes |
| 27 | amt_to_job_ratio | float64 | Group history | Yes |
| 28 | hour | int8 | Temporal | Yes |
| 29 | day_of_week | object | Temporal | Yes |
| 30 | distance_km | float64 | Geographic | No |
| 31 | age | float64 | Base | Yes |

The feature dictionary workbook supplies equations, inputs, missing-history behavior and source provenance for all 31 engineered inputs. The raw transaction schema contains 17 fields; fitted NoGeo selects 22 engineered inputs. Counts refer to distinct contracts. Numeric medians and categorical vocabularies are saved fitted artifacts; no values are learned from a live submitted transaction.

## 8 Behavioral definition and correction

Mostafa’s BEHAVIORAL_FEATURES contains 14 inputs. Earlier R07 derived its drop list from WP2 Full minus WP2 NoBehavior schemas, removing only the 12 per-card features. This incorrectly retained two group-history ratios under a broad NoBehavior label. The corrected grouping comes directly from WP1, not a difference between previously saved schemas.

Table 4. Removed from the corrected NoBehavior variant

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

## 9 Causal construction and missing context

For a transaction at t, eligible history uses timestamps strictly less than t. Rolling windows are [t-w,t); equal-time events exclude one another. Per-card counts, amount statistics and previous-transaction time use genuine prior events. Standard deviation is population ddof=0; z-score needs at least two observations and positive deviation. amount_vs_card_median is a difference. Group means use all relevant earlier category/job events. No target label is used in construction.

![Figure 6](frontend/figures/eda_behavior_geography.png)

Figure 6. Full observed prior-24-hour count range and registered-location distance distributions. Associations are descriptive, not isolated feature effects.

Cold start has no preceding records; partial local history has only stored rows. An optional six-column context ledger accepts trans_num, cc_num, trans_date_trans_time, amt, category and job, without labels. The backend filters current/future timestamps and rejects duplicate/conflicting context identities. Context completeness is not assumed merely because a file or some records exist. The response and UI warnings identify cold/partial/provided context and missing baselines.

Numeric history gaps use saved preprocessing rather than invented historical values. Scientific-notation card strings/numeric payloads are rejected. Expanding a rounded spreadsheet value to digits does not recover its original identifier. Exact card digits should be preserved as text.

## 10 Chronological research and selection protocol

Table 5. WP3.1 Validation roles

| Role | Rows | Fraud | First timestamp | Last timestamp |
|---|---|---|---|---|
| stopping | 86445 | 485 | 2020-03-06 07:16:43 | 2020-04-13 03:26:17 |
| calibration fit | 43223 | 221 | 2020-04-13 03:27:27 | 2020-05-02 11:09:29 |
| calibration selection | 43223 | 315 | 2020-05-02 11:10:22 | 2020-05-20 23:13:48 |
| threshold selection | 43222 | 244 | 2020-05-20 23:15:07 | 2020-06-06 03:04:42 |
| candidate selection | 43222 | 273 | 2020-06-06 03:06:18 | 2020-06-21 12:13:37 |

![Figure 7](docs/diagrams/offline_research.png)

Figure 7. All four candidates share stopping membership and four later chronological calibration/selection roles. No calibrator refit follows method selection.

Controlled models fit Train=1,037,340 and use the first Validation third (86,445 rows) for early stopping. The remaining rows form four disjoint later blocks. Boundaries are chronological with distinct adjacent timestamps. R06/R07 separately retain the existing middle-third threshold/final-third evaluation protocol for comparison. Operational selection results must not be mixed with those ablation populations.

Hyperparameter development previously exposed broader Validation, and historical Test had already been observed. The selection program reads only Train/Validation. Engineering diagnosis separately examined five user-supplied Test cases; those cases were not used to adjust the model-selection/calibration/threshold program. Full selected-model Test evaluation followed freezing. This is not a claim of pristine prospective independence.

## 11 Models preprocessing and reuse validation

Table 6. Shared controlled XGBoost settings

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

Table 7. Behavioral feature group and decision policy

| Condition | Inputs | AP | Precision | Recall | F1 | Cost |
|---|---|---|---|---|---|---|
| Full31 fixed 0.5 | 31 | 0.956325 | 0.7555 | 0.9381 | 0.8369 | 413 |
| Full31 cost selected | 31 | 0.956325 | 0.8699 | 0.9052 | 0.8872 | 462 |
| Base17 fixed 0.5 | 17 | 0.913648 | 0.3180 | 0.9652 | 0.4784 | 1214 |
| Base17 cost selected | 17 | 0.913648 | 0.5914 | 0.9323 | 0.7237 | 613 |

![Figure 8](frontend/figures/innovation_comparison.png)

Figure 8. Corrected Base17 versus Full31 states on the same final Validation third. Conditions differing only by threshold reuse the same fitted predictions.

Base17 contains no WP1 behavioral inputs. Base plus all 14 behavioral inputs is Full31. R06 uses raw-score fixed 0.5 or the original middle-third empirical cost selection; these are separate from the operational calibrated policy. Base cost falls from 1,214 to 613, but Full cost rises from 413 to 462 on the final third. The report retains this mixed outcome rather than claiming universal improvement.

The implemented contribution is a documented integration and empirical analysis of established methods, not invention of boosting, Platt scaling or SHAP. Costs are hypothetical error units; no verified financial savings are asserted.

## 13 Corrected R07 feature ablations

Table 8. Same controlled final Validation third

| Variant | Inputs | AP | Recall | F1 | Cost |
|---|---|---|---|---|---|
| Full | 31 | 0.956325 | 0.905222 | 0.887204 | 462 |
| NoGeo | 22 | 0.956621 | 0.905222 | 0.908738 | 437 |
| NoTemporal | 29 | 0.896239 | 0.899420 | 0.747588 | 678 |
| NoBehavior | 17 | 0.913648 | 0.932302 | 0.723724 | 613 |

![Figure 9](frontend/figures/ablation_comparison.png)

Figure 9. Valid Full31, NoGeo22, NoTemporal29 and corrected NoBehavior17. Earlier 19-feature results are excluded.

Table 9. Checkpoint stopping and local inference timing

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

Table 10. Identical candidate-selection population of 43222 transactions

| Candidate | Inputs | AP | Precision | Recall | F1 | Cost |
|---|---|---|---|---|---|---|
| Full | 31 | 0.937765 | 0.8374 | 0.8864 | 0.8612 | 295 |
| NoGeo | 22 | 0.938895 | 0.8265 | 0.8901 | 0.8571 | 291 |
| NoTemporal | 29 | 0.853050 | 0.7482 | 0.7619 | 0.7550 | 590 |
| NoBehavior | 17 | 0.892913 | 0.7239 | 0.8645 | 0.7880 | 386 |

No candidate meets 90% recall on the later selection block. NoGeo is selected by the prespecified fallback: recall 0.8901098901 versus Full 0.8864468864, with cost 291 versus 295 and 22 versus 31 features. Precision and F1 are slightly lower than Full. This is a bounded operational preference, not proof of statistical or universal superiority. The unmet later-development recall target remains a scientific readiness qualification.

The candidate decision, fitted calibration, threshold and preprocessing were frozen before full selected-model Historical Test evaluation. Test results and the five manually reported cases did not drive a switch or retuning.

## 15 Calibration and frozen decision policy

Table 11. NoGeo calibration method-selection block

| Method | Brier | Log loss | ECE | AP |
|---|---|---|---|---|
| identity | 0.001771206 | 0.007149400 | 0.004168672 | 0.982604 |
| platt | 0.000665999 | 0.002581085 | 0.000334673 | 0.982604 |
| isotonic | 0.000700976 | 0.005467739 | 0.000300625 | 0.967546 |

Platt calibration has the minimum method-selection Brier score under the prespecified tie order identity, Platt, isotonic. The selected transformation is q=expit(a*logit(clip(p,1e-12,1-1e-12))+b), with a=1.0764528628216998 and b=-3.2929947792027474. It is fitted only on calibration_fit and is not refitted after method choice. ECE uses ten fixed equal-width probability bins and is interpreted alongside Brier and log loss under severe imbalance.

![Figure 10](docs/diagrams/calibration_policy.png)

Figure 10. Raw p, saved calibration and backend decision q >= threshold are separate steps. TreeSHAP does not decompose the calibrated probability.

The frozen calibrated review threshold is 0.085576720055864877, operator >=. Risk boundaries are 0.042788360027932439, 0.085576720055864877, 0.5427883600279324; labels are Low, Medium, High, Critical. Equality at the review threshold enters High. Risk score is 100q. The frontend displays backend decisions and risk labels instead of independently reimplementing cutoffs.

The 90% recall constraint applies to threshold-selection development data. It is not a guarantee on the later selection block, Historical Test or future transactions. Calibration is applied exactly once, with positive class 1. NoGeo uses its own fitted calibrator and threshold, not the previous Full policy.

## 16 Paired uncertainty and temporal robustness

![Figure 11](frontend/figures/operational_comparison.png)

Figure 11. Candidate policies on the same later development population. The recall target is shown rather than silently treated as met.

Table 12. NoGeo minus Full paired 95 percent intervals

| Measure | Lower | Upper |
|---|---|---|
| AP | -0.001837 | 0.003902 |
| Recall | -0.015426 | 0.014737 |
| Precision | -0.022637 | 0.000000 |
| F1 | -0.012085 | 0.003758 |
| Cost | -30.525000 | 26.050000 |
| Alert_Rate | -0.000063 | 0.000300 |

The analysis uses 500 paired circular moving-block bootstrap replicates of seven calendar days, seed 42. Both models receive identical resampled blocks. The cost difference point estimate is -4, but its interval spans zero, as do the AP and recall intervals. Selection therefore does not establish a clear statistical advantage. Fewer direct geographical inputs reduce a dependency, but do not prove removal of geographic proxies or improved fairness.

Table 13. NoGeo chronological selection slices

| Slice | Transactions | Recall | Cost |
|---|---|---|---|
| 1 | 10806 | 0.8689 | 72 |
| 2 | 10806 | 0.9583 | 24 |
| 3 | 10805 | 0.8077 | 92 |
| 4 | 10805 | 0.9191 | 103 |

Slices are descriptive small-sample observations. Resampling captures dependence of fixed predictions on historical temporal blocks; it does not include uncertainty from the full training/search process or establish future distributional stability.

## 17 Frozen historical Test results

Table 14. Selected NoGeo Platt policy on 555719 Test transactions

| Measure | Value |
|---|---|
| AP | 0.9370433883 |
| ROC_AUC | 0.9989139095 |
| Accuracy | 0.9986252045 |
| Balanced_Accuracy | 0.9544959155 |
| Precision | 0.7736821245 |
| Recall | 0.91002331 |
| F1 | 0.8363324764 |
| Specificity | 0.9989685209 |
| MCC | 0.8384232822 |
| Brier | 0.0007080570702 |
| Log_Loss | 0.003013517429 |
| ECE | 0.0003129522542 |
| Cost | 2115 |
| Alerts | 2523 |
| Alert_Rate | 0.004540064313 |

Table 15. Actual confusion counts and denominators

| TN | FP | FN | TP | Fraud | Flags |
|---|---|---|---|---|---|
| 553003 | 571 | 193 | 1952 | 2145 | 2523 |

Average Precision uses average_precision_score and is not relabelled trapezoidal area under the precision-recall curve. ROC-AUC measures ranking across both classes; precision, recall and false alerts expose the practical rare-class trade-off. Accuracy is secondary. Hypothetical cost is 8FN+FP, with no conversion into money.

Historical Test had already been observed. The complete corrective evaluation occurred after the versioned model/preprocessing/calibrator/threshold tuple was frozen. No independent new evaluation population was available in the supplied artifacts. Test recall exceeds 90% here, but the later development selection target was not met and no future guarantee follows.

## 18 Precision recall and ROC curves

Both curves use genuine frozen selected-model probabilities and canonical labels. Redundant collinear precision-recall vertices may be removed for export, preserving curve geometry. No points are invented from aggregate scores.

![Figure 12](frontend/figures/historical_test_pr.png)

Figure 12. Frozen NoGeo precision-recall curve; historical Test AP is 0.9370433883.

![Figure 13](frontend/figures/historical_test_roc.png)

Figure 13. Frozen NoGeo ROC curve; ROC-AUC is 0.9989139095.

## 19 Calibration cost and review capacity

![Figure 14](frontend/figures/historical_test_calibration.png)

Figure 14. Observed historical Test reliability of raw and Platt-calibrated selected-model scores; ten uniform bins do not establish bank calibration.

Table 16. Development candidate-selection review budgets

| Budget | Reviewed | Captured | Precision | Recall |
|---|---|---|---|---|
| 0.5% | 216 | 213 | 0.9861 | 0.7802 |
| 1.0% | 432 | 257 | 0.5949 | 0.9414 |
| 1.5% | 648 | 264 | 0.4074 | 0.9670 |
| 2.0% | 864 | 266 | 0.3079 | 0.9744 |
| 5.0% | 2161 | 269 | 0.1245 | 0.9853 |

![Figure 15](frontend/figures/cost_threshold.png)

Figure 15. Actual threshold-selection development cost curve. The frozen cutoff was selected before Test.

Top-k budgets rank calibrated score descending, then transaction ID ascending. They are separate development-capacity scenarios, not a Test budget claim or a replacement for the live scalar threshold. Cost units omit labor, recovery and customer-friction costs.

## 20 Comparison with the previous operational release

Table 17. Same historically observed Test population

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

Table 18. Selected-model Test confidence intervals

| Metric | Lower 95 | Upper 95 |
|---|---|---|
| AP | 0.922096 | 0.947979 |
| Precision | 0.741594 | 0.797011 |
| Recall | 0.88817 | 0.92757 |
| F1 | 0.814973 | 0.853084 |
| Cost | 1752.88 | 2518.1 |
| Brier | 0.000560794 | 0.00086701 |

Intervals use 200 circular seven-day block bootstrap replicates, seed 42, with fixed model/calibration/threshold. Block resampling can change transaction volume while keeping calendar-block exposure paired; these are descriptive historical uncertainty intervals, not a prospective performance warranty.

## 21 Global exact TreeSHAP evidence

Explanations use the selected NoGeo booster, its exact saved iteration range and fitted sparse preprocessing. Contributions from one-hot columns are summed back to the actual 22 fitted inputs. Base margin plus feature contributions reconstructs raw XGBoost log-odds. The 120-row outcome-stratified sample uses up to 30 cases per TP/TN/FP/FN outcome, seed 42. Weighted global importance uses population-stratum/sample-stratum counts. Maximum observed additivity error is 1.14440918e-05.

![Figure 16](frontend/figures/shap_importance.png)

Figure 16. Leading ten population-weighted mean absolute raw-margin contributions; no raw customer values or identifiers are displayed.

![Figure 17](frontend/figures/shap_beeswarm.png)

Figure 17. Actual signed contributions for the illustrative stratified sample. Unweighted points are not a population density estimate.

SHAP describes the fitted model, not causation or confirmed fraud. Contributions are not additive changes to final Platt-calibrated probability. Source sample membership is hash recorded; personal raw inputs are excluded from public deliverables.

## 22 Representative correct predictions

Local examples select the lexicographically first canonical transaction ID within each frozen Test outcome. This deterministic illustration is not a random estimate of typical behavior. Labels identify benchmark outcomes; bars show genuine signed raw-margin contributions.

![Figure 18](frontend/figures/waterfall_TP.png)

Figure 18. True-positive illustration from the actual selected booster; all remaining features are aggregated explicitly.

![Figure 19](frontend/figures/waterfall_TN.png)

Figure 19. True-negative illustration; contributions reconstruct raw margin, not calibrated probability.

## 23 Representative errors and model limits

Selected Test still has 193 false negatives and 571 false positives. A positive contribution can occur in a legitimate benchmark case; a low calibrated score can occur for labelled fraud. No explanation of a model error is promoted into an unverified causal explanation of fraud.

![Figure 20](frontend/figures/waterfall_FP.png)

Figure 20. Genuine false-positive example; model risk evidence is not evidence of wrongdoing.

![Figure 21](frontend/figures/waterfall_FN.png)

Figure 21. Genuine false-negative example; uncertainty and missed fraud remain despite improved aggregate recall.

## 24 Investigation of the five reported transactions

Table 19. Calibrated percentages for distinct observed or reconstructed scenarios

| Case | Reported old UI | Old full context | Old isolated cold | New full context | New cold |
|---|---|---|---|---|---|
| 1 | 1.74% | 99.94% | 1.70% | 99.96% | 1.80% |
| 2 | 10.85% | 4.60% | 10.34% | 3.98% | 17.64% |
| 3 | 3.04% | 99.27% | 3.04% | 99.46% | 0.87% |
| 4 | 4.16% | 96.65% | 4.16% | 98.22% | 6.30% |
| 5 | 0.03% | 99.22% | 0.03% | 99.47% | 0.05% |

All five IDs match positive labels in frozen Test. Original per-case UI percentages are user-supplied transcription; original API payloads and database context were unavailable. Reconstructed canonical IDs/timestamps are distinguished from the rounded pasted table. Literal scientific-notation card strings and numeric JSON card values are rejected. Rounded expanded digit strings are accepted but cannot restore lost identity.

All 31 live features match offline prepared features under identical relevant causal history. Cold start changes 13-14 features. Isolated cold replay reproduces three rounded old UI percentages; a batch containing only these five reproduces the October percentage as well. The December percentage remains slightly different, so exact original-run reproduction is qualified rather than fabricated.

The small personal-care case is a genuine false negative under complete history for both releases: old calibrated probability about 4.60%, new about 3.98%. Four other complete-context cases are flagged. The new cold-start score for the personal-care case happens to exceed its threshold, an incidental outcome that does not make missing history preferable. No model or threshold was tuned to these five cases.

Reported old risk labels and Below threshold decisions are consistent with their probabilities and old threshold 16.6132%. The evidence identifies a context/input-provenance problem and a genuine model miss; it does not establish an independent conflicting UI threshold. The new backend always reports cold/partial/provided context and uses the authoritative saved policy.

## 25 Application architecture and live inference

![Figure 22](docs/diagrams/overall_architecture.png)

Figure 22. Preserved frontend and companion share the actual selected model, saved calibration and SQLite service.

![Figure 23](docs/diagrams/live_inference.png)

Figure 23. Raw validation and causal context precede 31-feature engineering, then explicit selection of 22 fitted inputs.

The native web interface keeps Avisa’s wordmark, seven navigation views, original layouts, cards, bars, forms, CSV flow and explanation dialog. Base style.css and refinements.css remain byte-identical to the verified foundation. Changes are scientific labels, model metadata and necessary history/decision semantics, not a redesign.

The API validates raw types, identifier strings, finite values, coordinates and dates. Batch rows are processed chronologically and successful rows commit independently; partial failures remain visible. Missing or corrupted artifact bindings fail explicitly. Native selected checkpoints and UBJSON/JSON portable runtime agree exactly. No online learning or external explanation service is used.

## 26 History persistence and explanation integration

![Figure 24](docs/diagrams/database_history.png)

Figure 24. Identical retries require matching validated content and the current model identity. Earlier-release histories require a separate workspace or explicit migration; no history is deleted.

![Figure 25](docs/diagrams/explainability_flow.png)

Figure 25. Stored feature snapshots are selected in the actual final model order before exact TreeSHAP.

![Figure 26](docs/diagrams/frontend_backend.png)

Figure 26. Presentation adapters expose saved current results; both interfaces use the same backend and authoritative risk policy.

A six-column optional causal context file contains no labels; current/future rows are excluded and identifier conflicts are rejected. Context coverage remains unverified unless independently established by the diagnostic fixture. For the controlled replay, all necessary preceding card/category/job records were verified against canonical metadata/features. Normal local inputs are not silently presented as fully contextualized benchmark replays.

## 27 Executed verification and reproducibility

Table 20. Execution records and their scopes

| Check | Verified record |
|---|---|
| WP1 original regression | 22 executed; 0 failures/errors/skips |
| WP2 preserved historical regressions | 50 executed; 0 failures/errors/skips |
| WP3 preserved historical regressions | 49 executed; 0 failures/errors/skips |
| Current application and WP3.1 tests | 59 executed; 0 failures/errors/skips |
| Browser workflows | 21; PASS |
| Responsive layout cases | 35 across five dimensions |
| Selected native portable parity | 815054 Validation/Test predictions; zero mismatches |
| Corrected NoBehavior17 portable parity | 259335 Validation rows; zero mismatches |
| Reported and representative case parity | Five reported cases plus labelled outcome/threshold/risk representatives |
| Fresh extraction and installation | PASS |

Historical-source WP2/WP3 tests preserve compatibility evidence for original artifacts and do not legitimize the superseded feature definition as a current experiment. Corrected feature groups, active schema, fitted calibration, threshold boundaries, stale-model history rejection, cold start, chronology, duplicates, partial CSV behavior, SHAP and UI metadata have separate current regressions. Unexecuted checks are not marked passed.

Runtime is Python3.12 with pinned numerical/model/application dependencies. setup.bat creates a local environment; start.bat serves loopback port8000, start_demo.bat uses a new isolated history on8001, and start_streamlit.bat serves8501. Full research datasets are unnecessary for normal startup. Scientific reproduction requires the separately preserved prepared-data snapshot and training/protocol records.

## 28 Team contribution and competition attribution

Table 21. Supplied responsibilities and later corrective work

| Member | Original assigned package | Evidence and qualification |
|---|---|---|
| Mostafa | WP1 D01-D07 | Authoritative data/feature pipeline and prepared snapshot |
| Raha | WP2 M01-M07 | Historical model/optimization and original handoff artifacts |
| Radmehr | WP3 R01-R07 | Original evaluation/explanation/innovation work; corrected scope distinguished |
| Avisa | WP4 A01-A07 | Original application/frontend preserved as design foundation |

The 28-task assignment is an internal allocation, not an official competition checklist or independent proof of personal authorship. Subsequent integration/audit/UI work and WP3.1 correction, training, model reselection, diagnostics and documentation include Codex assistance. Original packages and releases remain unchanged. No mentor identity or institution is invented.

The official competition source [20] was previously reviewed on 11 December 2026. Registration, rights, participant understanding/disclosures, current organizer deadlines and presentation timing remain separate submission checks. This phase produces no presentation slides, video, public publishing or deployment. Participants must review and be able to defend the data lineage, experiments, model choice, missing-context behavior and assistance used.

The revised task matrix traces original 28 assignments and corrective F01-F16 acceptance evidence. Historical M01-M03/M05-M06 artifact-recovery qualifications and the approved M04 exclusion remain explicit. Corrected R06/R07 results derive from actual saved outputs rather than relabelling earlier numbers.

## 29 Limitations and readiness

No candidate reached 90% recall on the later candidate-selection block. NoGeo is the prespecified fallback choice, with small differences and paired intervals spanning zero. Test recall 91.00% does not erase the development limitation. Model/calibration/policy choices were frozen before complete selected-model Test evaluation; earlier Test observation and five separately diagnosed user cases mean no pristine holdout claim is justified.

The dataset is synthetic and mostly continuing-card evaluation. Exact upstream revision/seed/raw CSV hashes and independently confirmed downstream licence remain missing. No real-bank evaluation was identified in supplied materials. Earlier broader Validation exposure, single controlled seed, shared selected hyperparameters and limited block-bootstrap scope constrain generalization claims.

Cold/partial history legitimately changes model inputs and can change scores substantially. Missing context is disclosed; it is not repaired with invented events or fraud labels. The original five-case API payloads/history are unavailable, leaving one exact displayed percentage unreproduced. One complete-context fraud remains a genuine miss. Removing direct geography does not remove all geographic proxies or establish fairness. The preserved form still requests the original 17 raw fields and the pipeline derives all 31; fewer fitted model inputs do not mean geographic data collection or processing has been eliminated.

Costs are hypothetical. The corrective policy improves recall and cost on historically observed Test while reducing precision/F1 and slightly worsening Brier. Local CPU timings and SQLite/browser checks do not establish deployment-scale throughput, authentication, adversarial resilience, banking integration, regulatory certification or financial savings.

Engineering integration and the local prototype can be ready after executed acceptance and fresh extraction checks. Scientific interpretation, public redistribution and competition submission remain qualified by these evidence limits, rights and participant/organizer review. The documentation records those conditions rather than declaring them solved.

## 30 References

[1] Andrea Dal Pozzolo, Giacomo Boracchi, Olivier Caelen, Cesare Alippi, Gianluca Bontempi. Credit Card Fraud Detection: A Realistic Modeling and a Novel Learning Strategy. IEEE Transactions on Neural Networks and Learning Systems, 2018. DOI: 10.1109/TNNLS.2017.2736643. [Verified source](https://pubmed.ncbi.nlm.nih.gov/28920909/).

[2] Haibo He, E.A. Garcia. Learning from Imbalanced Data. IEEE Transactions on Knowledge and Data Engineering, 2009. DOI: 10.1109/TKDE.2008.239. [Verified source](https://doi.org/10.1109/tkde.2008.239).

[3] C. Whitrow, D. J. Hand, P. Juszczak, D. Weston, N. M. Adams. Transaction aggregation as a strategy for credit card fraud detection. Data Mining and Knowledge Discovery, 2009. DOI: 10.1007/s10618-008-0116-z. 2009 volume 18 print issue; first online publication was 2008. [Verified source](https://doi.org/10.1007/s10618-008-0116-z).

[4] Leo Breiman. Random Forests. Machine Learning, 2001. DOI: 10.1023/A:1010933404324. [Verified source](https://link.springer.com/article/10.1023/A:1010933404324).

[5] Jerome H. Friedman. Greedy function approximation: A gradient boosting machine. The Annals of Statistics, 2001. DOI: 10.1214/aos/1013203451. [Verified source](https://doi.org/10.1214/aos/1013203451).

[6] Tianqi Chen, Carlos Guestrin. XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016. DOI: 10.1145/2939672.2939785. Crossref main-title field is abbreviated; full title verified on original paper. [Verified source](https://www.kdd.org/kdd2016/papers/files/rfp0697-chenAemb.pdf).

[7] Guolin Ke, Qi Meng, Thomas Finley, Taifeng Wang, Wei Chen, Weidong Ma, Qiwei Ye, Tie-Yan Liu. LightGBM: A Highly Efficient Gradient Boosting Decision Tree. Advances in Neural Information Processing Systems 30, 2017. [Verified source](https://papers.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html).

[8] Liudmila Prokhorenkova, Gleb Gusev, Aleksandr Vorobev, Anna Veronika Dorogush, Andrey Gulin. CatBoost: unbiased boosting with categorical features. Advances in Neural Information Processing Systems 31, 2018. [Verified source](https://proceedings.neurips.cc/paper/2018/hash/14491b756b3a51daac41c24863285549-Abstract.html).

[9] Takaya Saito, Marc Rehmsmeier. The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets. PLOS ONE, 2015. DOI: 10.1371/journal.pone.0118432. [Verified source](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0118432).

[10] John C. Platt. Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods. Author manuscript for Advances in Large Margin Classifiers, 1999. Manuscript dated 26 March 1999; no DOI asserted. [Verified source](https://home.cs.colorado.edu/~mozer/Teaching/syllabi/6622/papers/Platt1999.pdf).

[11] Alexandru Niculescu-Mizil, Rich Caruana. Predicting good probabilities with supervised learning. Proceedings of the 22nd international conference on Machine learning  - ICML '05, 2005. DOI: 10.1145/1102351.1102430. [Verified source](https://www.cs.cornell.edu/~alexn/papers/calibration.icml05.crc.rev3.pdf).

[12] Bianca Zadrozny, Charles Elkan. Transforming classifier scores into accurate multiclass probability estimates. Proceedings of the eighth ACM SIGKDD international conference on Knowledge discovery and data mining, 2002. DOI: 10.1145/775047.775151. [Verified source](https://www.cs.columbia.edu/~djhsu/ML/handouts/zadrozny2002kdd.pdf).

[13] Charles Elkan. The Foundations of Cost-Sensitive Learning. Proceedings of IJCAI, 2001. Page-range disagreement between indexes omitted. [Verified source](https://ijcai.org/proceedings/2001/133).

[14] Scott M. Lundberg, Su-In Lee. A Unified Approach to Interpreting Model Predictions. Advances in Neural Information Processing Systems 30, 2017. [Verified source](https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html).

[15] Scott M. Lundberg, Gabriel Erion, Hugh Chen, Alex DeGrave, Jordan M. Prutkin, Bala Nair, Ronit Katz, Jonathan Himmelfarb, Nisha Bansal, Su-In Lee. From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2020. DOI: 10.1038/s42256-019-0138-9. [Verified source](https://pubmed.ncbi.nlm.nih.gov/32607472/).

[16] Niklas Bussmann, Paolo Giudici, Dimitri Marinelli, Jochen Papenbrock. Explainable AI in Fintech Risk Management. Frontiers in Artificial Intelligence, 2020. DOI: 10.3389/frai.2020.00026. Credit-risk literature context; not evidence of this project having real-bank evaluation. [Verified source](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2020.00026/full).

[17] Takuya Akiba, Shotaro Sano, Toshihiko Yanase, Takeru Ohta, Masanori Koyama. Optuna: A Next-generation Hyperparameter Optimization Framework. Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining, 2019. DOI: 10.1145/3292500.3330701. Full title verified with official software citation and author preprint. [Verified source](https://github.com/optuna/optuna/blob/master/CITATION.cff).

[18] namebrandon. Sparkov Data Generation. GitHub repository, n.d.. Generator repository describes synthetic transactions; its MIT licence does not establish the downstream dataset licence. [Verified source](https://github.com/namebrandon/Sparkov_Data_Generation).

[19] kartik2112. Credit Card Transactions Fraud Detection Dataset. Kaggle dataset listing, n.d.. Listing URL/title verified; no readable body available. CC0 and upstream revision remain claims of supplied WP1 documents, not independently confirmed here. [Verified source](https://www.kaggle.com/datasets/kartik2112/fraud-detection).

[20] iWISE. AI and Web Programming Challenge. Official competition website, 2026. Reviewed 11 December 2026; deadline announced separately; presentation timing wording is internally inconsistent and needs organizer confirmation. [Verified source](https://iwise.org/categories/itech-category/ai-web-programming-challenge/).
