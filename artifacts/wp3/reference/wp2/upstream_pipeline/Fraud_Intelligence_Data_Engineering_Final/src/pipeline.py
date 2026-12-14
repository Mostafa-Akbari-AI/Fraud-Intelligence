"""Production-ready Fraud Feature Engineering Pipeline (Notebook-free).

Generates the exact 31-feature matrix (column names, order, dtypes, and semantics)
expected by Raha's final CatBoost model (`Model2.ipynb`) for:
1. Offline batch training/validation/test preparation (`transform_batch`).
2. Online single-transaction inference for UI/UX & API (`transform_single`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

import numpy as np
import pandas as pd

from .behavioral_features import (
    BEHAVIORAL_FEATURES,
    TransactionHistoryState,
    add_behavioral_features_batch,
)
from .data_cleaning import EXCLUDED_COLUMNS, clean_transactions
from .feature_engineering import add_stateless_features

# Exact 31 features in exact order used to train Raha's CatBoost model (Model2.ipynb)
MODEL_FEATURES: List[str] = [
    "merchant",
    "category",
    "amt",
    "gender",
    "city",
    "state",
    "lat",
    "long",
    "city_pop",
    "job",
    "merch_lat",
    "merch_long",
    "seconds_since_previous",
    "tx_count_prev_1h",
    "tx_count_prev_24h",
    "tx_count_prev_7d",
    "amt_mean_prev_30d",
    "amt_deviation_prev_30d",
    "amt_ratio_prev_30d",
    "amt_count_prev_30d",
    "amt_std_prev_30d",
    "amt_zscore_prev_30d",
    "amt_median_prev_30d",
    "amount_vs_card_median",
    "zip_category",
    "amt_to_category_ratio",
    "amt_to_job_ratio",
    "hour",
    "day_of_week",
    "distance_km",
    "age",
]

CATEGORICAL_FEATURES: List[str] = [
    "merchant",
    "category",
    "gender",
    "city",
    "state",
    "job",
    "zip_category",
    "day_of_week",
]

NUMERIC_FEATURES: List[str] = [
    col for col in MODEL_FEATURES if col not in CATEGORICAL_FEATURES
]

FEATURE_DTYPES: Dict[str, str] = {
    "merchant": "object",
    "category": "object",
    "amt": "float64",
    "gender": "object",
    "city": "object",
    "state": "object",
    "lat": "float64",
    "long": "float64",
    "city_pop": "int64",
    "job": "object",
    "merch_lat": "float64",
    "merch_long": "float64",
    "seconds_since_previous": "float64",
    "tx_count_prev_1h": "int64",
    "tx_count_prev_24h": "int64",
    "tx_count_prev_7d": "int64",
    "amt_mean_prev_30d": "float64",
    "amt_deviation_prev_30d": "float64",
    "amt_ratio_prev_30d": "float64",
    "amt_count_prev_30d": "float64",
    "amt_std_prev_30d": "float64",
    "amt_zscore_prev_30d": "float64",
    "amt_median_prev_30d": "float64",
    "amount_vs_card_median": "float64",
    "zip_category": "object",
    "amt_to_category_ratio": "float64",
    "amt_to_job_ratio": "float64",
    "hour": "int8",
    "day_of_week": "object",
    "distance_km": "float64",
    "age": "float64",
}

# Clean non-overlapping 4-group partition for Radmehr's Ablation Study (Model2.ipynb)
ABLATION_FEATURE_GROUPS: Dict[str, List[str]] = {
    "Base": [
        "merchant",
        "category",
        "amt",
        "gender",
        "job",
        "age",
    ],
    "Temporal": [
        "hour",
        "day_of_week",
    ],
    "Geographic": [
        "city",
        "state",
        "zip_category",
        "lat",
        "long",
        "city_pop",
        "merch_lat",
        "merch_long",
        "distance_km",
    ],
    "Behavioral": list(BEHAVIORAL_FEATURES),
}

MISSING_CATEGORY_SENTINEL: str = "__MISSING__"


def enforce_feature_schema(
    df: pd.DataFrame,
    for_catboost_inference: bool = False,
) -> pd.DataFrame:
    """Select exact 31 model features in exact order and enforce exact dtypes.

    Args:
        df: Engineered DataFrame containing all 31 model features.
        for_catboost_inference: If True, fills missing categorical strings with
            `__MISSING__` (matching `Model2.ipynb` CatBoost inference prep).
            Keep False when saving standard parquet datasets.
    """
    missing = [col for col in MODEL_FEATURES if col not in df.columns]
    if missing:
        raise ValueError(f"Engineered DataFrame missing model features: {missing}")

    out = df[MODEL_FEATURES].copy()

    for col, dtype_str in FEATURE_DTYPES.items():
        if dtype_str == "object":
            if for_catboost_inference:
                out[col] = (
                    out[col]
                    .fillna(MISSING_CATEGORY_SENTINEL)
                    .astype(str)
                    .astype("object")
                )
            else:
                out[col] = out[col].astype("object")
        else:
            out[col] = out[col].astype(dtype_str)

    # Guard against +/-inf in numeric columns
    for col in NUMERIC_FEATURES:
        vals = out[col].to_numpy(dtype=np.float64)
        if np.isinf(vals).any():
            raise ValueError(f"Non-finite (+/-inf) value detected in feature '{col}'.")

    return out.reset_index(drop=True)


class FraudFeaturePipeline:
    """End-to-end feature pipeline supporting both batch and single-transaction scoring.

    Usage (UI/UX or API — no Notebook required):
        pipe = FraudFeaturePipeline()
        pipe.fit_history(pd.read_csv("ui_ux/sample_history.csv"))
        X_one = pipe.transform_single(new_tx_dict, update_state=True)
    """

    def __init__(self, state: Optional[TransactionHistoryState] = None) -> None:
        self.state = state if state is not None else TransactionHistoryState()

    def fit_history(self, df_history: pd.DataFrame) -> "FraudFeaturePipeline":
        """Load historical transactions into the internal state store."""
        if df_history is not None and len(df_history) > 0:
            cleaned_hist = clean_transactions(
                df_history, require_target=False, dataset_name="history"
            )
            self.state.ingest_dataframe(cleaned_hist)
        return self

    def transform_batch(
        self,
        df_transactions: pd.DataFrame,
        df_history: Optional[pd.DataFrame] = None,
        for_catboost_inference: bool = False,
    ) -> pd.DataFrame:
        """Transform a batch of raw transactions into the exact 31-feature matrix.

        Args:
            df_transactions: Raw transactions to score/prepare.
            df_history: Optional prior history DataFrame (e.g., training transactions
                when transforming test transactions).
            for_catboost_inference: Whether to replace missing categoricals with
                `__MISSING__` for direct CatBoost `.predict_proba()` calls.
        """
        cleaned_target = clean_transactions(
            df_transactions, require_target=False, dataset_name="transactions"
        )
        cleaned_hist = (
            clean_transactions(df_history, require_target=False, dataset_name="history")
            if (df_history is not None and len(df_history) > 0)
            else None
        )

        with_stateless = add_stateless_features(cleaned_target)
        with_behavioral = add_behavioral_features_batch(
            with_stateless, df_history=cleaned_hist
        )
        return enforce_feature_schema(
            with_behavioral, for_catboost_inference=for_catboost_inference
        )

    def transform_single(
        self,
        transaction: Mapping[str, Any],
        update_state: bool = False,
        for_catboost_inference: bool = False,
    ) -> pd.DataFrame:
        """Transform a single raw transaction dict into a 1-row 31-feature DataFrame.

        Args:
            transaction: Mapping containing all required raw transaction fields.
            update_state: If True, appends this transaction to `self.state` AFTER
                computing its features (preserving strict `< t` zero-leakage).
            for_catboost_inference: If True, applies `__MISSING__` sentinel to
                missing categoricals for direct CatBoost inference.
        """
        df_one = pd.DataFrame([dict(transaction)])
        cleaned_one = clean_transactions(
            df_one, require_target=False, dataset_name="single_transaction"
        )
        with_stateless = add_stateless_features(cleaned_one)

        beh_values = self.state.compute_for_transaction(cleaned_one.iloc[0].to_dict())
        for col, val in beh_values.items():
            with_stateless[col] = val

        features_df = enforce_feature_schema(
            with_stateless, for_catboost_inference=for_catboost_inference
        )

        if update_state:
            self.state.update(cleaned_one.iloc[0].to_dict())

        return features_df

    def save_state(self, path: str | Path) -> Path:
        """Save the pipeline's TransactionHistoryState to JSON."""
        return self.state.save(path)

    @classmethod
    def from_state_file(cls, path: str | Path) -> "FraudFeaturePipeline":
        """Instantiate a pipeline directly from a saved JSON state file."""
        return cls(state=TransactionHistoryState.load(path))

# WP3.1 release contract is shared with model loading and research, while original WP1 sources remain unchanged.
_contract_file=next((parent/'feature_groups.json' for parent in Path(__file__).resolve().parents if (parent/'feature_groups.json').is_file() and (parent/'backend.py').is_file()),None)
if _contract_file is not None:
 import json as _contract_json
 _contract=_contract_json.loads(_contract_file.read_text(encoding='utf8'))
 if MODEL_FEATURES!=_contract['groups']['full'] or BEHAVIORAL_FEATURES!=_contract['groups']['behavioral']:raise ValueError('WP1 release feature contract mismatch')
 ABLATION_FEATURE_GROUPS={'Base':[f for f in _contract['groups']['static_current'] if f not in _contract['groups']['geographic']+_contract['groups']['temporal']],'Temporal':_contract['groups']['temporal'],'Geographic':_contract['groups']['geographic'],'Behavioral':_contract['groups']['behavioral']}
