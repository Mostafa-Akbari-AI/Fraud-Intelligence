# Fraud Intelligence Executive Summary

WP3.1 v2 | 13 December 2026

Fraud Intelligence

Executive summary | WP3.1 corrective release | iWISE Challenge 13

## Correction and operational choice

Fraud Intelligence is a local explainable fraud-review prototype built on a synthetic transaction benchmark. WP3.1 corrects an incomplete behavioral ablation, re-evaluates controlled experiments, reconsiders the operational model and verifies raw-input inference across the application. Mostafa’s authoritative pipeline defines 31 inputs and 14 behavioral features. The corrected NoBehavior model removes all 14 and uses exactly 17 inputs. Only that affected classifier was trained; three compatible checkpoints were reused after dataset, schema, preprocessing, code and prediction checks.

The prespecified development workflow selected XGBoost NoGeo with 22 inputs, independently fitted Platt calibration and q >= 0.085576720055864877. No candidate attained the 90% recall target on the later candidate-selection population: NoGeo had the highest recall, 89.01%, and was selected using the declared fallback. Its cost and AP advantages over Full were small and their paired confidence intervals include zero. After freezing the selection, historical Test AP was 0.9370433883, precision 0.773682, recall 0.910023 and F1 0.836332. Counts were TN=553003, FP=571, FN=193, TP=1952.

## Frozen historical Test

| Measure | NoGeo22 with its fitted Platt policy |
|---|---|
| AP / ROC-AUC | 0.937043 / 0.998914 |
| Precision / Recall / F1 | 0.773682 / 0.910023 / 0.836332 |
| TN / FP / FN / TP | 553003 / 571 / 193 / 1952 |
| Test rows / fraud / flags | 555719 / 2145 / 2523 |
| Hypothetical 8FN+FP | 2115 |

The final policy is q >= 0.08557672005586488. Test was already observed in project development. The complete selected-model Test evaluation followed the new operational freeze. Five user-supplied Test cases were separately diagnosed for engineering and were not tuning inputs.

## Data and causal features

For a transaction at t, eligible history uses timestamps strictly less than t. Rolling windows are [t-w,t); equal-time events exclude one another. Per-card counts, amount statistics and previous-transaction time use genuine prior events. Standard deviation is population ddof=0; z-score needs at least two observations and positive deviation. amount_vs_card_median is a difference. Group means use all relevant earlier category/job events. No target label is used in construction.

Prepared chronological Train / Validation / Test contain 1,037,340 / 259,335 / 555,719 rows. The synthetic source is associated with Sparkov and a Kaggle listing. Exact prepared files are fingerprinted, but the upstream revision, generator seed, raw CSV hashes and independently confirmed downstream licence remain unavailable.

## Controlled experiments and defensible selection

Mostafa’s BEHAVIORAL_FEATURES contains 14 inputs. Earlier R07 derived its drop list from WP2 Full minus WP2 NoBehavior schemas, removing only the 12 per-card features. This incorrectly retained two group-history ratios under a broad NoBehavior label. The corrected grouping comes directly from WP1, not a difference between previously saved schemas.

The corrected NoBehavior17 R07 result has AP 0.913648, precision 0.591411, recall 0.932302, F1 0.723724 and cost 613 on the final 86,445 Validation rows. Full, NoGeo and NoTemporal checkpoints were reused only after data, stopping membership, schema, preprocessing, version, training-code and full Validation-prediction replay checks. Original 19 results remain historical only.

R06 shares the actual Full and corrected17 prediction arrays across fixed and cost-selected policies. Full cost moves 413 to462; corrected17 moves 1214 to613. The holdout result therefore does not support a blanket claim that development cost selection improves every condition.

The operational protocol separates calibration fitting, calibration-method selection, threshold selection and later candidate selection chronologically. Identity, Platt and isotonic were compared independently for all four candidates. No calibrator refit followed selection. NoGeo achieved recall 0.890110 and cost 291 on the candidate block, versus Full recall 0.886447 and cost 295. None reached 90%, so NoGeo was selected under the prespecified fallback. Paired time-block confidence intervals include zero; fewer features and these modest point differences do not establish universal superiority.

On historically observed Test the corrective release misses 38 fewer frauds and adds 195 false alerts compared with the previous operational Full release, reducing hypothetical cost by 109. Precision, F1 and Brier worsen. The comparison uses the same Test population after freezing, and must be read as a tradeoff rather than dominance.

## Explanations and error investigation

Explanations use the selected NoGeo booster, its exact saved iteration range and fitted sparse preprocessing. Contributions from one-hot columns are summed back to the actual 22 fitted inputs. Base margin plus feature contributions reconstructs raw XGBoost log-odds. The 120-row outcome-stratified sample uses up to 30 cases per TP/TN/FP/FN outcome, seed 42. Weighted global importance uses population-stratum/sample-stratum counts. Maximum observed additivity error is 1.14440918e-05.

![Selected model explanation](frontend/figures/shap_importance.png)

Actual selected-booster raw-margin contributions. SHAP is not causal and does not add to calibrated probability.

## Five reported transactions and integration

All five IDs match positive labels in frozen Test. Original per-case UI percentages are user-supplied transcription; original API payloads and database context were unavailable. Reconstructed canonical IDs/timestamps are distinguished from the rounded pasted table. Literal scientific-notation card strings and numeric JSON card values are rejected. Rounded expanded digit strings are accepted but cannot restore lost identity.

All 31 live features match offline prepared features under identical relevant causal history. Cold start changes 13-14 features. Isolated cold replay reproduces three rounded old UI percentages; a batch containing only these five reproduces the October percentage as well. The December percentage remains slightly different, so exact original-run reproduction is qualified rather than fabricated.

The small personal-care case is a genuine false negative under complete history for both releases: old calibrated probability about 4.60%, new about 3.98%. Four other complete-context cases are flagged. The new cold-start score for the personal-care case happens to exceed its threshold, an incidental outcome that does not make missing history preferable. No model or threshold was tuned to these five cases.

Reported old risk labels and Below threshold decisions are consistent with their probabilities and old threshold 16.6132%. The evidence identifies a context/input-provenance problem and a genuine model miss; it does not establish an independent conflicting UI threshold. The new backend always reports cold/partial/provided context and uses the authoritative saved policy.

## Executed engineering checks

Current application: 59 tests passed. Preserved historical source suites: WP1 22, WP2 50 and WP3 49 passed. Actual browser verification passed 21 workflows and 35 responsive layouts across five dimensions with zero page errors. The same 16 reconstructed reported/outcome/threshold/risk cases agree across native model, portable runtime, backend, API, custom UI and actual Streamlit script, at probability tolerance 1e-7. Complete-context raw replay first verifies all 31 engineered features. Selected native/portable Validation and Test predictions agree exactly across 815,054 rows. Corrected17 native/portable parity covers 259,335 Validation rows.

## Contributions, preserved design and limits

Mostafa: original WP1. Raha: original WP2. Radmehr: original WP3. Avisa: original WP4 and frontend. Original submissions/releases are preserved. Avisa’s seven-view layout, navigation, wordmark, components and original styles remain the foundation. WP3.1 correction, diagnostics, integration and documentation include Codex assistance. The internal 28-task matrix is separate from the corrective 16-item acceptance matrix.

The fresh extraction/setup/inference execution record is included in evidence. These local checks do not prove bank-scale security, deployment readiness or financial savings. The benchmark is synthetic, historically exposed and mostly continuing-card evaluation; no independent compatible cohort was found. Dataset rights, participant understanding/disclosures and current organizer requirements remain external review conditions. No public publishing, deployment, slides or video occurred.
