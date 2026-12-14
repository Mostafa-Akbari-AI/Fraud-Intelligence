# Reproducibility and executed verification

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

## 10 Chronological research and selection protocol

WP3.1 Validation roles

| Role | Rows | Fraud | First timestamp | Last timestamp |
|---|---|---|---|---|
| stopping | 86445 | 485 | 2020-03-06 07:16:43 | 2020-04-13 03:26:17 |
| calibration fit | 43223 | 221 | 2020-04-13 03:27:27 | 2020-05-02 11:09:29 |
| calibration selection | 43223 | 315 | 2020-05-02 11:10:22 | 2020-05-20 23:13:48 |
| threshold selection | 43222 | 244 | 2020-05-20 23:15:07 | 2020-06-06 03:04:42 |
| candidate selection | 43222 | 273 | 2020-06-06 03:06:18 | 2020-06-21 12:13:37 |

![All four candidates share stopping membership and four later chronological calibration/selection roles. No calibrator refit follows method selection.](docs/diagrams/offline_research.png)

All four candidates share stopping membership and four later chronological calibration/selection roles. No calibrator refit follows method selection.

Controlled models fit Train=1,037,340 and use the first Validation third (86,445 rows) for early stopping. The remaining rows form four disjoint later blocks. Boundaries are chronological with distinct adjacent timestamps. R06/R07 separately retain the existing middle-third threshold/final-third evaluation protocol for comparison. Operational selection results must not be mixed with those ablation populations.

Hyperparameter development previously exposed broader Validation, and historical Test had already been observed. The selection program reads only Train/Validation. Engineering diagnosis separately examined five user-supplied Test cases; those cases were not used to adjust the model-selection/calibration/threshold program. Full selected-model Test evaluation followed freezing. This is not a claim of pristine prospective independence.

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

## 27 Executed verification and reproducibility

Execution records and their scopes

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

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.
