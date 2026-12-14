"""Leakage-free behavioral feature engineering (batch + real-time stateful inference).

Computes all 14 behavioral features using strictly past transactions (`timestamp < t`):
Card-level (12):
  1. seconds_since_previous
  2. tx_count_prev_1h
  3. tx_count_prev_24h
  4. tx_count_prev_7d
  5. amt_mean_prev_30d
  6. amt_deviation_prev_30d
  7. amt_ratio_prev_30d
  8. amt_count_prev_30d   (stored as float64 for exact Model2.ipynb parity)
  9. amt_std_prev_30d     (population std, ddof=0)
 10. amt_zscore_prev_30d  (defined when count >= 2 and std > 0)
 11. amt_median_prev_30d
 12. amount_vs_card_median
Group-level expanding (2):
 13. amt_to_category_ratio
 14. amt_to_job_ratio

All calculations exclude the current transaction and any simultaneous transactions
sharing the exact same timestamp (`t_hist < t_current`), and never touch `is_fraud`.
`TransactionHistoryState` enforces idempotent deduplication via `trans_num`.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import numpy as np
import pandas as pd

WINDOW_1H_SEC: int = 3600
WINDOW_24H_SEC: int = 86400
WINDOW_7D_SEC: int = 7 * 86400
WINDOW_30D_SEC: int = 30 * 86400

BEHAVIORAL_FEATURES: List[str] = [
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
    "amt_to_category_ratio",
    "amt_to_job_ratio",
]


def _to_epoch_seconds(ts_series: pd.Series) -> np.ndarray:
    """Convert timezone-naive datetime Series to int64 epoch seconds."""
    dt = pd.to_datetime(ts_series, errors="raise")
    return dt.to_numpy(dtype="datetime64[s]").astype("int64")


def _compute_card_behavioral_batch(
    combined: pd.DataFrame,
) -> pd.DataFrame:
    """Vectorized strictly-past card-level behavioral features on a combined timeline."""
    n = len(combined)
    work = combined[["cc_num", "trans_date_trans_time", "trans_num", "amt"]].copy()
    work["_row_id"] = np.arange(n, dtype=np.int64)
    work["_ts"] = _to_epoch_seconds(work["trans_date_trans_time"])
    work["_amt"] = pd.to_numeric(work["amt"], errors="raise").to_numpy(dtype=np.float64)

    work = work.sort_values(
        ["cc_num", "_ts", "trans_num"], kind="mergesort"
    ).reset_index(drop=True)

    sec_since_prev = np.full(n, np.nan, dtype=np.float64)
    cnt_1h = np.zeros(n, dtype=np.int64)
    cnt_24h = np.zeros(n, dtype=np.int64)
    cnt_7d = np.zeros(n, dtype=np.int64)
    amt_mean_30d = np.full(n, np.nan, dtype=np.float64)
    amt_dev_30d = np.full(n, np.nan, dtype=np.float64)
    amt_ratio_30d = np.full(n, np.nan, dtype=np.float64)
    amt_cnt_30d = np.zeros(n, dtype=np.float64)
    amt_std_30d = np.full(n, np.nan, dtype=np.float64)
    amt_zscore_30d = np.full(n, np.nan, dtype=np.float64)
    amt_median_30d = np.full(n, np.nan, dtype=np.float64)
    amt_vs_median = np.full(n, np.nan, dtype=np.float64)

    all_ts = work["_ts"].to_numpy(dtype=np.int64)
    all_amt = work["_amt"].to_numpy(dtype=np.float64)

    for _, idx in work.groupby("cc_num", sort=False).indices.items():
        pos = np.asarray(idx, dtype=np.int64)
        ts = all_ts[pos]
        amts = all_amt[pos]

        # Strictly earlier index (excludes current and simultaneous timestamps)
        right = np.searchsorted(ts, ts, side="left")

        # 1. seconds_since_previous
        has_prev = right > 0
        if np.any(has_prev):
            prev_ts = ts[right[has_prev] - 1]
            sec_since_prev[pos[has_prev]] = (ts[has_prev] - prev_ts).astype(np.float64)

        # 2-4. Velocity counts
        left_1h = np.searchsorted(ts, ts - WINDOW_1H_SEC, side="left")
        left_24h = np.searchsorted(ts, ts - WINDOW_24H_SEC, side="left")
        left_7d = np.searchsorted(ts, ts - WINDOW_7D_SEC, side="left")
        cnt_1h[pos] = right - left_1h
        cnt_24h[pos] = right - left_24h
        cnt_7d[pos] = right - left_7d

        # 5-10. 30-day rolling monetary stats (prefix sums)
        left_30d = np.searchsorted(ts, ts - WINDOW_30D_SEC, side="left")
        c30 = right - left_30d
        amt_cnt_30d[pos] = c30.astype(np.float64)

        csum = np.concatenate([[0.0], np.cumsum(amts)])
        csum_sq = np.concatenate([[0.0], np.cumsum(amts ** 2)])

        h_sum = csum[right] - csum[left_30d]
        h_sum_sq = csum_sq[right] - csum_sq[left_30d]

        h_mean = np.divide(
            h_sum, c30, out=np.full(len(pos), np.nan, dtype=np.float64), where=c30 > 0
        )
        h_var = (
            np.divide(
                h_sum_sq,
                c30,
                out=np.full(len(pos), np.nan, dtype=np.float64),
                where=c30 > 0,
            )
            - h_mean ** 2
        )
        h_var = np.where(np.isnan(h_var), np.nan, np.maximum(h_var, 0.0))
        h_std = np.sqrt(h_var)

        amt_mean_30d[pos] = h_mean
        amt_dev_30d[pos] = amts - h_mean
        amt_ratio_30d[pos] = np.divide(
            amts,
            h_mean,
            out=np.full(len(pos), np.nan, dtype=np.float64),
            where=(~np.isnan(h_mean)) & (h_mean > 0.0),
        )
        amt_std_30d[pos] = h_std

        valid_z = (c30 >= 2) & (~np.isnan(h_std)) & (h_std > 0.0)
        amt_zscore_30d[pos] = np.divide(
            amts - h_mean,
            h_std,
            out=np.full(len(pos), np.nan, dtype=np.float64),
            where=valid_z,
        )

        # 11-12. 30-day rolling median
        for j in range(len(pos)):
            l_j = left_30d[j]
            r_j = right[j]
            if r_j > l_j:
                med = float(np.median(amts[l_j:r_j]))
                amt_median_30d[pos[j]] = med
                amt_vs_median[pos[j]] = amts[j] - med

    out_sorted = pd.DataFrame(
        {
            "_row_id": work["_row_id"].to_numpy(),
            "seconds_since_previous": sec_since_prev,
            "tx_count_prev_1h": cnt_1h,
            "tx_count_prev_24h": cnt_24h,
            "tx_count_prev_7d": cnt_7d,
            "amt_mean_prev_30d": amt_mean_30d,
            "amt_deviation_prev_30d": amt_dev_30d,
            "amt_ratio_prev_30d": amt_ratio_30d,
            "amt_count_prev_30d": amt_cnt_30d,
            "amt_std_prev_30d": amt_std_30d,
            "amt_zscore_prev_30d": amt_zscore_30d,
            "amt_median_prev_30d": amt_median_30d,
            "amount_vs_card_median": amt_vs_median,
        }
    )
    out = out_sorted.sort_values("_row_id", kind="mergesort").drop(columns=["_row_id"])
    return out.reset_index(drop=True)


def _compute_group_expanding_ratio_batch(
    combined: pd.DataFrame,
    group_col: str,
) -> np.ndarray:
    """Compute strictly past expanding-mean amount ratio for `category` or `job`.

    Transactions sharing the exact same timestamp are aggregated together and
    excluded from each other's prior baseline.
    """
    work = combined[[group_col, "trans_date_trans_time", "amt"]].copy()
    work["_row_id"] = np.arange(len(work), dtype=np.int64)
    work["_ts"] = _to_epoch_seconds(work["trans_date_trans_time"])
    work["_amt"] = pd.to_numeric(work["amt"], errors="raise").astype("float64")

    stats = (
        work.groupby([group_col, "_ts"], dropna=False, sort=False)["_amt"]
        .agg(["sum", "count"])
        .reset_index()
        .sort_values("_ts", kind="mergesort")
    )

    grouped = stats.groupby(group_col, dropna=False, sort=False)
    stats["prior_sum"] = grouped["sum"].cumsum() - stats["sum"]
    stats["prior_count"] = grouped["count"].cumsum() - stats["count"]
    stats["prior_mean"] = stats["prior_sum"] / stats["prior_count"].replace(0, np.nan)

    merged = work[["_row_id", group_col, "_ts", "_amt"]].merge(
        stats[[group_col, "_ts", "prior_mean"]],
        on=[group_col, "_ts"],
        how="left",
        validate="many_to_one",
        sort=False,
    )
    merged = merged.sort_values("_row_id", kind="mergesort")

    ratio = merged["_amt"] / merged["prior_mean"]
    ratio = ratio.replace([np.inf, -np.inf], np.nan)
    return ratio.to_numpy(dtype=np.float64)


def add_behavioral_features_batch(
    df_target: pd.DataFrame,
    df_history: Optional[pd.DataFrame] = None,
) -> pd.DataFrame:
    """Compute all 14 strictly-past behavioral features for a batch DataFrame.

    If `df_history` is provided, transactions in `df_history` are combined into the
    chronological timeline so `df_target` sees prior history (strictly `< t`) without
    any future leakage. Only rows belonging to `df_target` are returned.
    """
    needed = ["cc_num", "trans_date_trans_time", "trans_num", "amt", "category", "job"]

    if df_history is not None and len(df_history) > 0:
        hist_part = df_history[needed].copy()
        n_hist = len(hist_part)
        combined = pd.concat([hist_part, df_target[needed].copy()], ignore_index=True)
    else:
        n_hist = 0
        combined = df_target[needed].copy().reset_index(drop=True)

    card_feats = _compute_card_behavioral_batch(combined)
    cat_ratio = _compute_group_expanding_ratio_batch(combined, "category")
    job_ratio = _compute_group_expanding_ratio_batch(combined, "job")

    result = df_target.copy().reset_index(drop=True)
    for col in card_feats.columns:
        result[col] = card_feats[col].iloc[n_hist:].to_numpy()

    result["amt_to_category_ratio"] = cat_ratio[n_hist:]
    result["amt_to_job_ratio"] = job_ratio[n_hist:]
    return result


class TransactionHistoryState:
    """Idempotent, serializable state store for real-time / UI single-transaction inference.

    Maintains:
    - `seen_trans_nums`: Set of ingested `trans_num` IDs to guarantee idempotency
      (preventing duplicate transaction ingestion from corrupting velocity/amount features).
    - Per-card sorted event lists `[(timestamp_sec, amt), ...]` (optionally pruned
      beyond `retention_days` while preserving the latest transaction per card for
      `seconds_since_previous`).
    - Per-category and per-job historical sums/counts:
      - `category_buckets` / `job_buckets`: exact timestamp-bucketed sums/counts for
        arbitrary chronological or simultaneous-timestamp queries.
      - `base_category_totals` / `base_job_totals`: compacted historical totals
        `[sum, count, max_ts]` created via `compact_for_production()` so a full
        1.85M-row dataset compiles into a small, fast-loading JSON state file.
    """

    def __init__(self, retention_days: Optional[int] = None) -> None:
        self.retention_days = retention_days
        # Deduplication registry keyed by trans_num
        self.seen_trans_nums: Set[str] = set()
        self.duplicate_transactions_skipped: int = 0
        # cc_num (str) -> list of [ts_sec (int), amt (float)]
        self.card_events: Dict[str, List[List[float]]] = defaultdict(list)
        # group value (str) -> dict[ts_sec (int), [sum_amt, count]]
        self.category_buckets: Dict[str, Dict[int, List[float]]] = defaultdict(dict)
        self.job_buckets: Dict[str, Dict[int, List[float]]] = defaultdict(dict)
        # Compacted production baseline: group value (str) -> [sum_amt, count, max_ts_sec]
        self.base_category_totals: Dict[str, List[float]] = {}
        self.base_job_totals: Dict[str, List[float]] = {}
        self.total_ingested_transactions: int = 0

    def ingest_dataframe(self, df_history: pd.DataFrame) -> "TransactionHistoryState":
        """Populate state from a historical DataFrame (idempotent via `trans_num`)."""
        if df_history is None or len(df_history) == 0:
            return self

        ts_arr = _to_epoch_seconds(df_history["trans_date_trans_time"])
        cc_arr = df_history["cc_num"].astype(str).to_numpy()
        amt_arr = pd.to_numeric(df_history["amt"], errors="raise").to_numpy(
            dtype=np.float64
        )
        cat_arr = df_history["category"].astype(str).to_numpy()
        job_arr = df_history["job"].astype(str).to_numpy()
        has_trans_num = "trans_num" in df_history.columns
        tnum_arr = (
            df_history["trans_num"].astype(str).to_numpy()
            if has_trans_num
            else np.full(len(df_history), "", dtype=object)
        )

        for cc, ts, amt, cat, job, tnum in zip(
            cc_arr, ts_arr, amt_arr, cat_arr, job_arr, tnum_arr
        ):
            self._add_record(
                cc=cc,
                ts_sec=int(ts),
                amt=float(amt),
                category=cat,
                job=job,
                trans_num=str(tnum) if has_trans_num and tnum != "" else None,
            )

        self._sort_card_events()
        return self

    def update(self, transaction: Dict[str, Any]) -> bool:
        """Append a single transaction into the history state if not already seen.

        Deduplicates using `transaction["trans_num"]`.

        Returns:
            True if the transaction was newly added to state; False if it was
            already present (`trans_num` duplicate) and safely skipped.
        """
        raw_tnum = transaction.get("trans_num")
        tnum = (
            str(raw_tnum).strip()
            if raw_tnum is not None and not pd.isna(raw_tnum) and str(raw_tnum).strip() != ""
            else None
        )
        ts_sec = int(
            pd.Timestamp(transaction["trans_date_trans_time"])
            .to_datetime64()
            .astype("datetime64[s]")
            .astype("int64")
        )
        cc = str(transaction["cc_num"])
        amt = float(transaction["amt"])
        cat = str(transaction["category"])
        job = str(transaction["job"])

        added = self._add_record(
            cc=cc,
            ts_sec=ts_sec,
            amt=amt,
            category=cat,
            job=job,
            trans_num=tnum,
        )
        if not added:
            return False

        self.card_events[cc].sort(key=lambda pair: pair[0])
        if self.retention_days is not None:
            self._prune_card(cc, ts_sec)
        return True

    def _add_record(
        self,
        cc: str,
        ts_sec: int,
        amt: float,
        category: str,
        job: str,
        trans_num: Optional[str] = None,
    ) -> bool:
        if trans_num is not None:
            if trans_num in self.seen_trans_nums:
                self.duplicate_transactions_skipped += 1
                return False
            self.seen_trans_nums.add(trans_num)

        self.card_events[cc].append([ts_sec, amt])
        self._update_bucket(self.category_buckets, category, ts_sec, amt)
        self._update_bucket(self.job_buckets, job, ts_sec, amt)
        self.total_ingested_transactions += 1
        return True

    @staticmethod
    def _update_bucket(
        buckets: Dict[str, Dict[int, List[float]]],
        key: str,
        ts_sec: int,
        amt: float,
    ) -> None:
        group_map = buckets[key]
        if ts_sec in group_map:
            group_map[ts_sec][0] += amt
            group_map[ts_sec][1] += 1
        else:
            group_map[ts_sec] = [amt, 1]

    def _sort_card_events(self) -> None:
        for cc in self.card_events:
            self.card_events[cc].sort(key=lambda pair: pair[0])

    def _prune_card(self, cc: str, reference_ts: int) -> None:
        """Prune events older than retention_days while preserving the most recent prior event."""
        if self.retention_days is None:
            return
        cutoff = reference_ts - self.retention_days * 86400
        events = self.card_events.get(cc, [])
        if len(events) <= 1:
            return
        kept = [ev for ev in events if ev[0] >= cutoff]
        if not kept:
            kept = [events[-1]]
        self.card_events[cc] = kept

    def compact_for_production(
        self,
        retention_days: int = 30,
        keep_seen_trans_nums: bool = True,
    ) -> "TransactionHistoryState":
        """Compact state for lightweight production deployment (UI/UX & API).

        - Prunes per-card events older than `retention_days` relative to the global
          maximum historical timestamp while preserving each card's most recent
          transaction (required for `seconds_since_previous`).
        - Collapses timestamp-level `category_buckets` and `job_buckets` into compact
          `base_category_totals` / `base_job_totals` (`[sum, count, max_ts]`), keeping
          state file size small even after ingesting all 1.85M historical rows.
        """
        self.retention_days = retention_days
        self._sort_card_events()

        all_max_ts = [
            evs[-1][0] for evs in self.card_events.values() if len(evs) > 0
        ]
        if all_max_ts:
            global_max_ts = int(max(all_max_ts))
            for cc in list(self.card_events.keys()):
                self._prune_card(cc, global_max_ts)

        # Compact category buckets -> base_category_totals
        for cat, inner in list(self.category_buckets.items()):
            if not inner:
                continue
            b_sum, b_cnt, b_max = self.base_category_totals.get(cat, [0.0, 0, -1])
            for ts_k, (s_val, c_val) in inner.items():
                b_sum += float(s_val)
                b_cnt += int(c_val)
                if int(ts_k) > int(b_max):
                    b_max = int(ts_k)
            self.base_category_totals[cat] = [b_sum, int(b_cnt), int(b_max)]
        self.category_buckets.clear()

        # Compact job buckets -> base_job_totals
        for job, inner in list(self.job_buckets.items()):
            if not inner:
                continue
            b_sum, b_cnt, b_max = self.base_job_totals.get(job, [0.0, 0, -1])
            for ts_k, (s_val, c_val) in inner.items():
                b_sum += float(s_val)
                b_cnt += int(c_val)
                if int(ts_k) > int(b_max):
                    b_max = int(ts_k)
            self.base_job_totals[job] = [b_sum, int(b_cnt), int(b_max)]
        self.job_buckets.clear()

        if not keep_seen_trans_nums:
            self.seen_trans_nums.clear()

        return self

    @staticmethod
    def _prior_group_mean(
        buckets: Dict[str, Dict[int, List[float]]],
        base_totals: Dict[str, List[float]],
        key: str,
        current_ts: int,
    ) -> float:
        total_sum = 0.0
        total_cnt = 0

        base = base_totals.get(key)
        if base is not None:
            b_sum, b_cnt, b_max_ts = base
            if int(b_max_ts) < current_ts:
                total_sum += float(b_sum)
                total_cnt += int(b_cnt)

        group_map = buckets.get(key)
        if group_map:
            for ts_k, (s_val, c_val) in group_map.items():
                if ts_k < current_ts:
                    total_sum += float(s_val)
                    total_cnt += int(c_val)

        if total_cnt == 0:
            return float("nan")
        return total_sum / total_cnt

    def compute_for_transaction(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Compute all 14 strictly-past behavioral features for a single transaction.

        Cold-start behavior (new card with zero prior history):
        - `tx_count_prev_1h`, `tx_count_prev_24h`, `tx_count_prev_7d` = 0 (int64)
        - `amt_count_prev_30d` = 0.0 (float64)
        - `seconds_since_previous` and all 30-day monetary baseline features = NaN
        - `amt_to_category_ratio`, `amt_to_job_ratio` use global strictly-past group
          history if available (or NaN if unseen category/job).
        """
        ts_sec = int(
            pd.Timestamp(transaction["trans_date_trans_time"])
            .to_datetime64()
            .astype("datetime64[s]")
            .astype("int64")
        )
        cc = str(transaction["cc_num"])
        amt = float(transaction["amt"])
        cat = str(transaction["category"])
        job = str(transaction["job"])

        events = self.card_events.get(cc, [])
        if events:
            ts_arr = np.asarray([e[0] for e in events], dtype=np.int64)
            amt_arr = np.asarray([e[1] for e in events], dtype=np.float64)
            right = int(np.searchsorted(ts_arr, ts_sec, side="left"))
        else:
            ts_arr = np.empty(0, dtype=np.int64)
            amt_arr = np.empty(0, dtype=np.float64)
            right = 0

        if right > 0:
            sec_since_prev = float(ts_sec - ts_arr[right - 1])
            left_1h = int(np.searchsorted(ts_arr[:right], ts_sec - WINDOW_1H_SEC, side="left"))
            left_24h = int(np.searchsorted(ts_arr[:right], ts_sec - WINDOW_24H_SEC, side="left"))
            left_7d = int(np.searchsorted(ts_arr[:right], ts_sec - WINDOW_7D_SEC, side="left"))
            left_30d = int(np.searchsorted(ts_arr[:right], ts_sec - WINDOW_30D_SEC, side="left"))

            cnt_1h = int(right - left_1h)
            cnt_24h = int(right - left_24h)
            cnt_7d = int(right - left_7d)
            window_30d_amts = amt_arr[left_30d:right]
            cnt_30d = float(len(window_30d_amts))
        else:
            sec_since_prev = float("nan")
            cnt_1h = 0
            cnt_24h = 0
            cnt_7d = 0
            window_30d_amts = np.empty(0, dtype=np.float64)
            cnt_30d = 0.0

        if len(window_30d_amts) > 0:
            mean_30d = float(np.mean(window_30d_amts))
            dev_30d = float(amt - mean_30d)
            ratio_30d = float(amt / mean_30d) if mean_30d > 0.0 else float("nan")
            var_30d = max(float(np.mean(window_30d_amts ** 2) - mean_30d ** 2), 0.0)
            std_30d = float(np.sqrt(var_30d))
            zscore_30d = (
                float((amt - mean_30d) / std_30d)
                if (len(window_30d_amts) >= 2 and std_30d > 0.0)
                else float("nan")
            )
            median_30d = float(np.median(window_30d_amts))
            vs_median = float(amt - median_30d)
        else:
            mean_30d = float("nan")
            dev_30d = float("nan")
            ratio_30d = float("nan")
            std_30d = float("nan")
            zscore_30d = float("nan")
            median_30d = float("nan")
            vs_median = float("nan")

        cat_mean = self._prior_group_mean(
            self.category_buckets, self.base_category_totals, cat, ts_sec
        )
        job_mean = self._prior_group_mean(
            self.job_buckets, self.base_job_totals, job, ts_sec
        )

        cat_ratio = (
            float(amt / cat_mean)
            if (not np.isnan(cat_mean) and cat_mean > 0.0)
            else float("nan")
        )
        job_ratio = (
            float(amt / job_mean)
            if (not np.isnan(job_mean) and job_mean > 0.0)
            else float("nan")
        )

        return {
            "seconds_since_previous": sec_since_prev,
            "tx_count_prev_1h": cnt_1h,
            "tx_count_prev_24h": cnt_24h,
            "tx_count_prev_7d": cnt_7d,
            "amt_mean_prev_30d": mean_30d,
            "amt_deviation_prev_30d": dev_30d,
            "amt_ratio_prev_30d": ratio_30d,
            "amt_count_prev_30d": cnt_30d,
            "amt_std_prev_30d": std_30d,
            "amt_zscore_prev_30d": zscore_30d,
            "amt_median_prev_30d": median_30d,
            "amount_vs_card_median": vs_median,
            "amt_to_category_ratio": cat_ratio,
            "amt_to_job_ratio": job_ratio,
        }

    def save(self, path: str | Path) -> Path:
        """Persist state (including `seen_trans_nums` deduplication registry) to JSON."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema_version": "1.1.0",
            "retention_days": self.retention_days,
            "total_ingested_transactions": self.total_ingested_transactions,
            "duplicate_transactions_skipped": self.duplicate_transactions_skipped,
            "seen_trans_nums": sorted(self.seen_trans_nums),
            "card_events": dict(self.card_events),
            "category_buckets": {
                k: {str(ts): v for ts, v in inner.items()}
                for k, inner in self.category_buckets.items()
            },
            "job_buckets": {
                k: {str(ts): v for ts, v in inner.items()}
                for k, inner in self.job_buckets.items()
            },
            "base_category_totals": self.base_category_totals,
            "base_job_totals": self.base_job_totals,
        }
        with target.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        return target

    @classmethod
    def load(cls, path: str | Path) -> "TransactionHistoryState":
        """Reload a previously saved TransactionHistoryState JSON file."""
        source = Path(path)
        with source.open("r", encoding="utf-8") as fh:
            payload = json.load(fh)
        state = cls(retention_days=payload.get("retention_days"))
        state.total_ingested_transactions = int(
            payload.get("total_ingested_transactions", 0)
        )
        state.duplicate_transactions_skipped = int(
            payload.get("duplicate_transactions_skipped", 0)
        )
        state.seen_trans_nums = {str(x) for x in payload.get("seen_trans_nums", [])}
        for cc, evs in payload.get("card_events", {}).items():
            state.card_events[str(cc)] = [[int(e[0]), float(e[1])] for e in evs]
        for cat, inner in payload.get("category_buckets", {}).items():
            state.category_buckets[str(cat)] = {
                int(ts): [float(v[0]), int(v[1])] for ts, v in inner.items()
            }
        for job, inner in payload.get("job_buckets", {}).items():
            state.job_buckets[str(job)] = {
                int(ts): [float(v[0]), int(v[1])] for ts, v in inner.items()
            }
        for cat, vals in payload.get("base_category_totals", {}).items():
            state.base_category_totals[str(cat)] = [
                float(vals[0]),
                int(vals[1]),
                int(vals[2]),
            ]
        for job, vals in payload.get("base_job_totals", {}).items():
            state.base_job_totals[str(job)] = [
                float(vals[0]),
                int(vals[1]),
                int(vals[2]),
            ]
        state._sort_card_events()
        return state
