# Dataset and provenance

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

## 3 Dataset provenance and verified populations

The supplied WP1 v1.1 export derives from the kartik2112 Kaggle fraud-detection listing and is associated with Sparkov synthetic generation [18,19]. Exact local prepared files are identified by their source manifests and SHA-256 inventories. An upstream revision, generator seed/commit and original CSV hashes were not supplied. The Kaggle URL/title were verified during the previous documentation phase, but its licence body was unavailable; WP1’s CC0 statement remains independently unconfirmed. The generator’s MIT licence does not establish downstream dataset rights.

Canonical chronological prepared populations

| Split | Rows | Fraud | Legitimate |
|---|---|---|---|
| Train | 1,037,340 | 5,968 | 1,031,372 |
| Validation | 259,335 | 1,538 | 257,797 |
| Historical Test | 555,719 | 2,145 | 553,574 |

Original raw fraudTrain.csv has 1,296,675 rows and 7,506 positive labels; fraudTest.csv has 555,719 rows and 2,145 positives. Raw CSVs were not available for a fresh raw-data audit. Prepared metadata and labels support the current population checks. No independent compatible chronological population beyond the supplied splits was identified in these artifacts.

![Unchanged descriptive counts from the canonical WP1 snapshot; these are populations, not model scores.](frontend/figures/dataset_split.png)

Unchanged descriptive counts from the canonical WP1 snapshot; these are populations, not model scores.

Card overlap is substantial: the source audit reports 908 shared cards and approximately 99.97% known-card Test transactions. Sixteen Test-only cards have 163 records, all labelled fraud. Such simulator/cohort artifacts limit claims about unseen customers and future financial use.

## 4 Data quality and exploratory evidence

Original WP1 audit records report zero raw missing cells and exact duplicate rows, plus one ordering inversion addressed by chronological sorting. Engineered structural missingness is expected at cold start: 9,182 / 173 / 147 cells in prepared Train / Validation / Test. These source audit counts are distinguished from new corrective computations. Identifiers remain grouping/identity keys rather than model inputs; unix_time is excluded, and timestamps use dataset-naive wall-clock semantics.

![Prepared Train class distribution; vertical scale is logarithmic. Source: previously verified WP1 aggregate.](frontend/figures/eda_class_distribution.png)

Prepared Train class distribution; vertical scale is logarithmic. Source: previously verified WP1 aggregate.

![Actual prepared Train amount distributions, normalized within class. Logarithmic amount axis; dataset units do not establish financial-loss savings.](frontend/figures/eda_amount_distribution.png)

Actual prepared Train amount distributions, normalized within class. Logarithmic amount axis; dataset units do not establish financial-loss savings.

## 5 Temporal category and geographic patterns

The descriptive figures use frozen prepared Train columns and labels. Hourly/category prevalence is not a causal explanation, prospective forecast or fairness certification. Registered-location distance is not observed travel or live GPS. No new classifier selection is performed using these descriptive plots.

![Prepared Train positive-label prevalence by hour; no automatic timezone conversion is inferred.](frontend/figures/eda_hourly_fraud.png)

Prepared Train positive-label prevalence by hour; no automatic timezone conversion is inferred.

![Prepared Train category prevalence; denominators and original aggregate evidence remain available in the prior source package.](frontend/figures/eda_category_fraud.png)

Prepared Train category prevalence; denominators and original aggregate evidence remain available in the prior source package.

## 9 Causal construction and missing context

For a transaction at t, eligible history uses timestamps strictly less than t. Rolling windows are [t-w,t); equal-time events exclude one another. Per-card counts, amount statistics and previous-transaction time use genuine prior events. Standard deviation is population ddof=0; z-score needs at least two observations and positive deviation. amount_vs_card_median is a difference. Group means use all relevant earlier category/job events. No target label is used in construction.

![Full observed prior-24-hour count range and registered-location distance distributions. Associations are descriptive, not isolated feature effects.](frontend/figures/eda_behavior_geography.png)

Full observed prior-24-hour count range and registered-location distance distributions. Associations are descriptive, not isolated feature effects.

Cold start has no preceding records; partial local history has only stored rows. An optional six-column context ledger accepts trans_num, cc_num, trans_date_trans_time, amt, category and job, without labels. The backend filters current/future timestamps and rejects duplicate/conflicting context identities. Context completeness is not assumed merely because a file or some records exist. The response and UI warnings identify cold/partial/provided context and missing baselines.

Numeric history gaps use saved preprocessing rather than invented historical values. Scientific-notation card strings/numeric payloads are rejected. Expanding a rounded spreadsheet value to digits does not recover its original identifier. Exact card digits should be preserved as text.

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

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.
