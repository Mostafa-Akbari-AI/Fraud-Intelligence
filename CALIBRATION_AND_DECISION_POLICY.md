# Calibration and decision policy

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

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

## 19 Calibration cost and review capacity

![Observed historical Test reliability of raw and Platt-calibrated selected-model scores; ten uniform bins do not establish bank calibration.](frontend/figures/historical_test_calibration.png)

Observed historical Test reliability of raw and Platt-calibrated selected-model scores; ten uniform bins do not establish bank calibration.

Development candidate-selection review budgets

| Budget | Reviewed | Captured | Precision | Recall |
|---|---|---|---|---|
| 0.5% | 216 | 213 | 0.9861 | 0.7802 |
| 1.0% | 432 | 257 | 0.5949 | 0.9414 |
| 1.5% | 648 | 264 | 0.4074 | 0.9670 |
| 2.0% | 864 | 266 | 0.3079 | 0.9744 |
| 5.0% | 2161 | 269 | 0.1245 | 0.9853 |

![Actual threshold-selection development cost curve. The frozen cutoff was selected before Test.](frontend/figures/cost_threshold.png)

Actual threshold-selection development cost curve. The frozen cutoff was selected before Test.

Top-k budgets rank calibrated score descending, then transaction ID ascending. They are separate development-capacity scenarios, not a Test budget claim or a replacement for the live scalar threshold. Cost units omit labor, recovery and customer-friction costs.

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.

## Saved development reliability comparison

![Three methods on the identical method-selection block](frontend/figures/development_calibration_methods.png)

Saved identity, Platt and isotonic transformations; identical 43223-row method-selection block; no refitting.
