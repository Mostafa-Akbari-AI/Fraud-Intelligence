# Current system architecture

WP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.

## 25 Application architecture and live inference

![Preserved frontend and companion share the actual selected model, saved calibration and SQLite service.](docs/diagrams/overall_architecture.png)

Preserved frontend and companion share the actual selected model, saved calibration and SQLite service.

![Raw validation and causal context precede 31-feature engineering, then explicit selection of 22 fitted inputs.](docs/diagrams/live_inference.png)

Raw validation and causal context precede 31-feature engineering, then explicit selection of 22 fitted inputs.

The native web interface keeps Avisa’s wordmark, seven navigation views, original layouts, cards, bars, forms, CSV flow and explanation dialog. Base style.css and refinements.css remain byte-identical to the verified foundation. Changes are scientific labels, model metadata and necessary history/decision semantics, not a redesign.

The API validates raw types, identifier strings, finite values, coordinates and dates. Batch rows are processed chronologically and successful rows commit independently; partial failures remain visible. Missing or corrupted artifact bindings fail explicitly. Native selected checkpoints and UBJSON/JSON portable runtime agree exactly. No online learning or external explanation service is used.

## 26 History persistence and explanation integration

![Identical retries require matching validated content and the current model identity. Earlier-release histories require a separate workspace or explicit migration; no history is deleted.](docs/diagrams/database_history.png)

Identical retries require matching validated content and the current model identity. Earlier-release histories require a separate workspace or explicit migration; no history is deleted.

![Stored feature snapshots are selected in the actual final model order before exact TreeSHAP.](docs/diagrams/explainability_flow.png)

Stored feature snapshots are selected in the actual final model order before exact TreeSHAP.

![Presentation adapters expose saved current results; both interfaces use the same backend and authoritative risk policy.](docs/diagrams/frontend_backend.png)

Presentation adapters expose saved current results; both interfaces use the same backend and authoritative risk policy.

A six-column optional causal context file contains no labels; current/future rows are excluded and identifier conflicts are rejected. Context coverage remains unverified unless independently established by the diagnostic fixture. For the controlled replay, all necessary preceding card/category/job records were verified against canonical metadata/features. Normal local inputs are not silently presented as fully contextualized benchmark replays.

## Traceability

See [evidence registry](docs/science_evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.
