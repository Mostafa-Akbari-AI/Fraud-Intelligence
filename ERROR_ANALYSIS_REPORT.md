# Errors and the five reported cases

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

## 23 Representative errors and model limits

Selected Test still has 193 false negatives and 571 false positives. A positive contribution can occur in a legitimate benchmark case; a low calibrated score can occur for labelled fraud. No explanation of a model error is promoted into an unverified causal explanation of fraud.

![Genuine false-positive example; model risk evidence is not evidence of wrongdoing.](frontend/figures/waterfall_FP.png)

Genuine false-positive example; model risk evidence is not evidence of wrongdoing.

![Genuine false-negative example; uncertainty and missed fraud remain despite improved aggregate recall.](frontend/figures/waterfall_FN.png)

Genuine false-negative example; uncertainty and missed fraud remain despite improved aggregate recall.

## 24 Investigation of the five reported transactions

Calibrated percentages for distinct observed or reconstructed scenarios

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

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.
