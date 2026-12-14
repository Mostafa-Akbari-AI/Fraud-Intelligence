# Corrected innovation and ablations

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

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

## 12 Corrected R06 innovation experiments

Behavioral feature group and decision policy

| Condition | Inputs | AP | Precision | Recall | F1 | Cost |
|---|---|---|---|---|---|---|
| Full31 fixed 0.5 | 31 | 0.956325 | 0.7555 | 0.9381 | 0.8369 | 413 |
| Full31 cost selected | 31 | 0.956325 | 0.8699 | 0.9052 | 0.8872 | 462 |
| Base17 fixed 0.5 | 17 | 0.913648 | 0.3180 | 0.9652 | 0.4784 | 1214 |
| Base17 cost selected | 17 | 0.913648 | 0.5914 | 0.9323 | 0.7237 | 613 |

![Corrected Base17 versus Full31 states on the same final Validation third. Conditions differing only by threshold reuse the same fitted predictions.](frontend/figures/innovation_comparison.png)

Corrected Base17 versus Full31 states on the same final Validation third. Conditions differing only by threshold reuse the same fitted predictions.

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

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.
