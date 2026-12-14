"""Data loading, schema validation, and cleaning utilities for Fraud Intelligence.

Implements deterministic, leakage-free cleaning rules aligned with
`Dataset_Acquisition_Defense_Ready_EN.ipynb` and `Model2.ipynb`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional, Tuple

import numpy as np
import pandas as pd

REQUIRED_RAW_COLUMNS: List[str] = [
    "trans_date_trans_time",
    "cc_num",
    "merchant",
    "category",
    "amt",
    "gender",
    "city",
    "state",
    "zip",
    "lat",
    "long",
    "city_pop",
    "job",
    "dob",
    "trans_num",
    "merch_lat",
    "merch_long",
]

METADATA_COLUMNS: List[str] = [
    "trans_num",
    "cc_num",
    "amt",
    "trans_date_trans_time",
    "unix_time",
]

EXCLUDED_COLUMNS: List[str] = [
    "is_fraud",
    "Unnamed: 0",
    "cc_num",
    "trans_num",
    "first",
    "last",
    "street",
    "dob",
    "trans_date_trans_time",
    "unix_time",
    "zip",
]


def load_raw_csv(csv_path: str | Path) -> pd.DataFrame:
    """Load a raw fraud CSV file from a relative or absolute path."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Raw dataset file not found: {path}")
    return pd.read_csv(path)


def validate_required_columns(
    df: pd.DataFrame,
    required_columns: Iterable[str] = REQUIRED_RAW_COLUMNS,
    dataset_name: str = "dataset",
) -> None:
    """Ensure all required raw columns are present in the input DataFrame."""
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(
            f"{dataset_name} is missing required columns: {missing}"
        )


def standardize_zip_code(zip_series: pd.Series) -> pd.Series:
    """Convert raw ZIP values into 5-digit zero-padded strings.

    Handles integers, strings, and float-formatted ZIPs (e.g., 7030.0 -> '07030').
    """
    cleaned = (
        zip_series.astype(str)
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
        .str.zfill(5)
    )
    return cleaned.astype("object")


def clean_transactions(
    df: pd.DataFrame,
    require_target: bool = False,
    dataset_name: str = "transactions",
) -> pd.DataFrame:
    """Validate and clean raw transaction records without leaking target or future info.

    Operations:
    - Validates required raw columns.
    - Parses `trans_date_trans_time` as datetime and ensures no invalid timestamps.
    - Enforces numeric types on amount, coordinates, and `city_pop`.
    - Normalizes `cc_num` and `trans_num` identifiers cleanly.
    - Does NOT drop rows or impute structural missing values globally.
    """
    required = list(REQUIRED_RAW_COLUMNS)
    if require_target:
        required.append("is_fraud")
    validate_required_columns(df, required, dataset_name=dataset_name)

    cleaned = df.copy()

    # Parse transaction timestamps
    cleaned["trans_date_trans_time"] = pd.to_datetime(
        cleaned["trans_date_trans_time"],
        errors="coerce",
    )
    if cleaned["trans_date_trans_time"].isna().any():
        bad_count = int(cleaned["trans_date_trans_time"].isna().sum())
        raise ValueError(
            f"{dataset_name} contains {bad_count} invalid or missing "
            "`trans_date_trans_time` values."
        )

    # Numeric coercion for core continuous and integer columns
    for col in ["amt", "lat", "long", "merch_lat", "merch_long"]:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="raise").astype("float64")

    cleaned["city_pop"] = pd.to_numeric(cleaned["city_pop"], errors="raise").astype(
        "int64"
    )

    # Validate coordinate ranges
    if not cleaned["lat"].between(-90.0, 90.0).all():
        raise ValueError(f"{dataset_name} contains latitude values outside [-90, 90].")
    if not cleaned["merch_lat"].between(-90.0, 90.0).all():
        raise ValueError(
            f"{dataset_name} contains merchant latitude values outside [-90, 90]."
        )
    if not cleaned["long"].between(-180.0, 180.0).all():
        raise ValueError(
            f"{dataset_name} contains longitude values outside [-180, 180]."
        )
    if not cleaned["merch_long"].between(-180.0, 180.0).all():
        raise ValueError(
            f"{dataset_name} contains merchant longitude values outside [-180, 180]."
        )

    # Ensure string/object types for categorical raw fields (preserving NaNs if any)
    for col in ["merchant", "category", "gender", "city", "state", "job"]:
        cleaned[col] = cleaned[col].astype("object")

    # Ensure trans_num exists as string
    cleaned["trans_num"] = cleaned["trans_num"].astype(str)

    if require_target:
        cleaned["is_fraud"] = pd.to_numeric(
            cleaned["is_fraud"], errors="raise"
        ).astype("int64")
        unique_targets = set(cleaned["is_fraud"].unique().tolist())
        if not unique_targets.issubset({0, 1}):
            raise ValueError(
                f"{dataset_name} has invalid target values in `is_fraud`: {unique_targets}"
            )

    return cleaned


def extract_metadata(df: pd.DataFrame) -> pd.DataFrame:
    """Extract alignment metadata (ID, card, amount, timestamp) for a split."""
    cols = [c for c in METADATA_COLUMNS if c in df.columns]
    meta = df[cols].copy().reset_index(drop=True)
    if "trans_date_trans_time" in meta.columns:
        meta["trans_date_trans_time"] = pd.to_datetime(meta["trans_date_trans_time"])
    return meta


def chronological_train_val_split(
    df_train: pd.DataFrame,
    val_ratio: float = 0.20,
) -> Tuple[pd.Series, pd.Series, pd.Timestamp]:
    """Compute exact chronological Train/Validation masks matching Model2.ipynb.

    Cutoff rule:
        sorted_ts = trans_date_trans_time.sort_values(kind='mergesort')
        val_cutoff_time = sorted_ts.iloc[int(len(sorted_ts) * (1 - val_ratio))]
        train_mask = ts < val_cutoff_time
        val_mask   = ts >= val_cutoff_time
    """
    if not (0.0 < val_ratio < 1.0):
        raise ValueError(f"val_ratio must be in (0, 1), got {val_ratio}")

    timestamps = pd.to_datetime(df_train["trans_date_trans_time"])
    sorted_timestamps = timestamps.sort_values(kind="mergesort")
    cutoff_idx = int(len(sorted_timestamps) * (1.0 - val_ratio))
    val_cutoff_time = pd.Timestamp(sorted_timestamps.iloc[cutoff_idx])

    train_mask = timestamps < val_cutoff_time
    val_mask = timestamps >= val_cutoff_time

    if int(train_mask.sum()) == 0 or int(val_mask.sum()) == 0:
        raise ValueError(
            "Chronological split produced an empty Train or Validation partition."
        )

    if not (timestamps[train_mask].max() < timestamps[val_mask].min()):
        raise AssertionError(
            "Temporal leakage risk: Train max timestamp is not strictly earlier "
            "than Validation min timestamp."
        )

    return train_mask, val_mask, val_cutoff_time
