"""Stateless feature engineering (temporal, geographic, demographic, ZIP standardization).

All functions operate strictly on a single transaction's own fields without using
future records or target labels.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .data_cleaning import standardize_zip_code

EARTH_RADIUS_KM: float = 6371.0


def compute_haversine_distance_km(
    lat1: np.ndarray | pd.Series,
    lon1: np.ndarray | pd.Series,
    lat2: np.ndarray | pd.Series,
    lon2: np.ndarray | pd.Series,
) -> np.ndarray:
    """Compute great-circle distance in kilometers using the Haversine formula."""
    lat1_rad = np.radians(np.asarray(lat1, dtype=np.float64))
    lon1_rad = np.radians(np.asarray(lon1, dtype=np.float64))
    lat2_rad = np.radians(np.asarray(lat2, dtype=np.float64))
    lon2_rad = np.radians(np.asarray(lon2, dtype=np.float64))

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = (
        np.sin(dlat / 2.0) ** 2
        + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2.0) ** 2
    )
    a = np.clip(a, 0.0, 1.0)
    return (2.0 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))).astype(np.float64)


def compute_age_at_transaction(
    trans_time: pd.Series,
    dob: pd.Series,
) -> np.ndarray:
    """Compute cardholder age in completed years at the transaction date.

    Returns NaN when `dob` is missing/invalid or occurs after `trans_time`.
    """
    tx_dt = pd.to_datetime(trans_time, errors="coerce")
    dob_dt = pd.to_datetime(dob, errors="coerce")

    valid_dob = dob_dt.notna() & tx_dt.notna() & (dob_dt <= tx_dt)

    tx_year = tx_dt.dt.year.to_numpy(dtype=np.float64)
    dob_year = dob_dt.dt.year.to_numpy(dtype=np.float64)
    age_years = tx_year - dob_year

    tx_mmdd = (
        tx_dt.dt.month.to_numpy(dtype=np.float64) * 100.0
        + tx_dt.dt.day.to_numpy(dtype=np.float64)
    )
    dob_mmdd = (
        dob_dt.dt.month.to_numpy(dtype=np.float64) * 100.0
        + dob_dt.dt.day.to_numpy(dtype=np.float64)
    )

    birthday_not_reached = tx_mmdd < dob_mmdd
    age_years = age_years - birthday_not_reached.astype(np.float64)

    return np.where(valid_dob.to_numpy(), age_years, np.nan).astype(np.float64)


def add_stateless_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add all 5 stateless engineered features to a cleaned transaction DataFrame.

    Features added:
    - `zip_category` (object): 5-digit zero-padded ZIP string.
    - `hour` (int8): Hour of transaction in [0, 23].
    - `day_of_week` (object): English weekday name ('Monday'..'Sunday').
    - `distance_km` (float64): Customer-to-merchant Haversine distance in km.
    - `age` (float64): Completed years between `dob` and `trans_date_trans_time`.
    """
    result = df.copy()
    tx_dt = pd.to_datetime(result["trans_date_trans_time"], errors="coerce")
    if tx_dt.isna().any():
        raise ValueError("Invalid or missing `trans_date_trans_time` values.")

    result["zip_category"] = standardize_zip_code(result["zip"])
    result["hour"] = tx_dt.dt.hour.astype("int8")
    result["day_of_week"] = tx_dt.dt.day_name().astype("object")
    result["distance_km"] = compute_haversine_distance_km(
        result["lat"],
        result["long"],
        result["merch_lat"],
        result["merch_long"],
    )
    result["age"] = compute_age_at_transaction(tx_dt, result["dob"])

    return result
