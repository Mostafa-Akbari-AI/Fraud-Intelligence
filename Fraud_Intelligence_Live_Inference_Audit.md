# Fraud Intelligence Live Inference Audit

WP3.1 v2 | 13 December 2026

## 9 Causal construction and missing context

For a transaction at t, eligible history uses timestamps strictly less than t. Rolling windows are [t-w,t); equal-time events exclude one another. Per-card counts, amount statistics and previous-transaction time use genuine prior events. Standard deviation is population ddof=0; z-score needs at least two observations and positive deviation. amount_vs_card_median is a difference. Group means use all relevant earlier category/job events. No target label is used in construction.

Related scientific figure: figures/eda_behavior_geography.png (included in scientific documentation ZIP).

Cold start has no preceding records; partial local history has only stored rows. An optional six-column context ledger accepts trans_num, cc_num, trans_date_trans_time, amt, category and job, without labels. The backend filters current/future timestamps and rejects duplicate/conflicting context identities. Context completeness is not assumed merely because a file or some records exist. The response and UI warnings identify cold/partial/provided context and missing baselines.

Numeric history gaps use saved preprocessing rather than invented historical values. Scientific-notation card strings/numeric payloads are rejected. Expanding a rounded spreadsheet value to digits does not recover its original identifier. Exact card digits should be preserved as text.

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

## 25 Application architecture and live inference

Related scientific figure: diagrams/overall_architecture.png (included in scientific documentation ZIP).

Related scientific figure: diagrams/live_inference.png (included in scientific documentation ZIP).

The native web interface keeps Avisa’s wordmark, seven navigation views, original layouts, cards, bars, forms, CSV flow and explanation dialog. Base style.css and refinements.css remain byte-identical to the verified foundation. Changes are scientific labels, model metadata and necessary history/decision semantics, not a redesign.

The API validates raw types, identifier strings, finite values, coordinates and dates. Batch rows are processed chronologically and successful rows commit independently; partial failures remain visible. Missing or corrupted artifact bindings fail explicitly. Native selected checkpoints and UBJSON/JSON portable runtime agree exactly. No online learning or external explanation service is used.

## 26 History persistence and explanation integration

Related scientific figure: diagrams/database_history.png (included in scientific documentation ZIP).

Related scientific figure: diagrams/explainability_flow.png (included in scientific documentation ZIP).

Related scientific figure: diagrams/frontend_backend.png (included in scientific documentation ZIP).

A six-column optional causal context file contains no labels; current/future rows are excluded and identifier conflicts are rejected. Context coverage remains unverified unless independently established by the diagnostic fixture. For the controlled replay, all necessary preceding card/category/job records were verified against canonical metadata/features. Normal local inputs are not silently presented as fully contextualized benchmark replays.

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

The original user API payloads and complete user database were not supplied; exact reproduction is qualified. No raw card numbers, birth dates, names or addresses are published in this audit. Private source reconstructions remain outside delivery ZIPs.

## Identifier and explanation follow-up

All five expanded rounded identifiers differ from the canonical card identifiers and match zero preceding same-card records. Each canonical identifier has preceding records. Literal scientific strings and numeric JSON identifiers are rejected with HTTP422. Expanded rounded digit strings can pass syntax validation while losing identity. Category/job history can still be available, so this scenario is distinct from a fully empty cold start. This is a demonstrated failure mechanism, not proof of what was originally submitted. Sanitized per-case counts, reconstructed raw probabilities and all22 selected-model SHAP contributions are in evidence/identifier_and_shap_audit.json in the documentation ZIP. Contributions explain raw log-odds, not calibrated probability.

## Canonical case mapping and distinct rounded-identifier scenario

|Case|Transaction ID|Timestamp|Amount|New rounded-ID with genuine group history|
|---|---|---|---:|---:|
|1|e9989706afb4b7b0b346fd8b69fe6146|2020-10-08 22:32:09|798.05|99.4538%|
|2|f81258ae7af8711cb75156ca356015ed|2020-12-05 22:09:52|21.28|24.5967%|
|3|6736d580fbae1911b7f3117b1daedbc7|2020-06-30 23:16:40|917.97|99.0306%|
|4|c2a4a1fc199b9e710c6959b9d2f7a4f1|2020-07-20 03:05:54|8.39|78.2094%|
|5|562c70063fd7a6e9f17835c941379742|2020-09-27 03:14:02|1030.02|99.3442%|

Rounded expansion removes same-card history but can retain genuine category/job history. It must not be equated with an entirely empty cold start, and precision loss alone is not established as the cause of the original five low scores. The earliest verified offline/live divergence under cold start is feature construction. With matched causal history all31 features agree before model scoring. Sanitized stage traces, ordered input names and actual selected-model SHAP contributions are supplied in the documentation ZIP evidence directory. Unknown original payloads/history prevent a complete original-run replay.
