# Actual selected model explanations

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

## 21 Global exact TreeSHAP evidence

Explanations use the selected NoGeo booster, its exact saved iteration range and fitted sparse preprocessing. Contributions from one-hot columns are summed back to the actual 22 fitted inputs. Base margin plus feature contributions reconstructs raw XGBoost log-odds. The 120-row outcome-stratified sample uses up to 30 cases per TP/TN/FP/FN outcome, seed 42. Weighted global importance uses population-stratum/sample-stratum counts. Maximum observed additivity error is 1.14440918e-05.

![Leading ten population-weighted mean absolute raw-margin contributions; no raw customer values or identifiers are displayed.](frontend/figures/shap_importance.png)

Leading ten population-weighted mean absolute raw-margin contributions; no raw customer values or identifiers are displayed.

![Actual signed contributions for the illustrative stratified sample. Unweighted points are not a population density estimate.](frontend/figures/shap_beeswarm.png)

Actual signed contributions for the illustrative stratified sample. Unweighted points are not a population density estimate.

SHAP describes the fitted model, not causation or confirmed fraud. Contributions are not additive changes to final Platt-calibrated probability. Source sample membership is hash recorded; personal raw inputs are excluded from public deliverables.

## 22 Representative correct predictions

Local examples select the lexicographically first canonical transaction ID within each frozen Test outcome. This deterministic illustration is not a random estimate of typical behavior. Labels identify benchmark outcomes; bars show genuine signed raw-margin contributions.

![True-positive illustration from the actual selected booster; all remaining features are aggregated explicitly.](frontend/figures/waterfall_TP.png)

True-positive illustration from the actual selected booster; all remaining features are aggregated explicitly.

![True-negative illustration; contributions reconstruct raw margin, not calibrated probability.](frontend/figures/waterfall_TN.png)

True-negative illustration; contributions reconstruct raw margin, not calibrated probability.

## 23 Representative errors and model limits

Selected Test still has 193 false negatives and 571 false positives. A positive contribution can occur in a legitimate benchmark case; a low calibrated score can occur for labelled fraud. No explanation of a model error is promoted into an unverified causal explanation of fraud.

![Genuine false-positive example; model risk evidence is not evidence of wrongdoing.](frontend/figures/waterfall_FP.png)

Genuine false-positive example; model risk evidence is not evidence of wrongdoing.

![Genuine false-negative example; uncertainty and missed fraud remain despite improved aggregate recall.](frontend/figures/waterfall_FN.png)

Genuine false-negative example; uncertainty and missed fraud remain despite improved aggregate recall.

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.
