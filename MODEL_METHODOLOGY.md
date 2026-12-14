# Model methodology and compatibility

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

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

## 15 Calibration and frozen decision policy

NoGeo calibration method-selection block

| Method | Brier | Log loss | ECE | AP |
|---|---|---|---|---|
| identity | 0.001771206 | 0.007149400 | 0.004168672 | 0.982604 |
| platt | 0.000665999 | 0.002581085 | 0.000334673 | 0.982604 |
| isotonic | 0.000700976 | 0.005467739 | 0.000300625 | 0.967546 |

Platt calibration has the minimum method-selection Brier score under the prespecified tie order identity, Platt, isotonic. The selected transformation is q=expit(a*logit(clip(p,1e-12,1-1e-12))+b), with a=1.0764528628216998 and b=-3.2929947792027474. It is fitted only on calibration_fit and is not refitted after method choice. ECE uses ten fixed equal-width probability bins and is interpreted alongside Brier and log loss under severe imbalance.

![Raw p, saved calibration and backend decision q >= threshold are separate steps. TreeSHAP does not decompose the calibrated probability.](docs/diagrams/calibration_policy.png)

Raw p, saved calibration and backend decision q >= threshold are separate steps. TreeSHAP does not decompose the calibrated probability.

The frozen calibrated review threshold is 0.085576720055864877, operator >=. Risk boundaries are 0.042788360027932439, 0.085576720055864877, 0.5427883600279324; labels are Low, Medium, High, Critical. Equality at the review threshold enters High. Risk score is 100q. The frontend displays backend decisions and risk labels instead of independently reimplementing cutoffs.

The 90% recall constraint applies to threshold-selection development data. It is not a guarantee on the later selection block, Historical Test or future transactions. Calibration is applied exactly once, with positive class 1. NoGeo uses its own fitted calibrator and threshold, not the previous Full policy.

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.
