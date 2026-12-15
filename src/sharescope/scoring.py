"""Load the ShareScope inputs, validate them and compute scores.

All scores are on a 1-5 scale where 5 is always the better outcome
(for cost and setup, 5 means cheapest / easiest).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

CRITERIA = ["security", "latency", "cost", "cross_cloud", "setup"]
CAPABILITIES = ["live_access", "privacy_safe_join", "bulk_delivery", "non_native_recipient"]
WEIGHT_TOLERANCE = 1e-6


class InputError(ValueError):
    """Raised when an input file is missing columns or holds invalid values."""


@dataclass(frozen=True)
class Inputs:
    criteria: pd.DataFrame
    methods: pd.DataFrame
    needs: pd.DataFrame
    vendors: pd.DataFrame


def _require_columns(df: pd.DataFrame, columns: list[str], name: str) -> None:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise InputError(f"{name}: missing columns {missing}")


def _check_weights(values: pd.Series, label: str) -> None:
    if (values < 0).any():
        raise InputError(f"{label}: weights must be non-negative")
    if abs(float(values.sum()) - 1.0) > WEIGHT_TOLERANCE:
        raise InputError(f"{label}: weights must sum to 1.0 (got {values.sum():.4f})")


def load_inputs(data_dir: str | Path) -> Inputs:
    data_dir = Path(data_dir)
    criteria = pd.read_csv(data_dir / "criteria.csv")
    methods = pd.read_csv(data_dir / "methods.csv")
    needs = pd.read_csv(data_dir / "needs.csv")
    vendors = pd.read_csv(data_dir / "vendors.csv")

    _require_columns(criteria, ["criterion_id", "criterion", "weight"], "criteria.csv")
    _require_columns(methods, ["method_id", "method", *CRITERIA, *CAPABILITIES], "methods.csv")
    _require_columns(needs, ["need_id", "customer_need", "required_capability", *CRITERIA], "needs.csv")
    _require_columns(vendors, ["vendor", "sharing_offer", "clean_room_offer", "source_url"], "vendors.csv")

    if list(criteria["criterion_id"]) != CRITERIA:
        raise InputError(f"criteria.csv: criterion_id must be exactly {CRITERIA} in that order")
    _check_weights(criteria["weight"], "criteria.csv")

    scores = methods[CRITERIA]
    if not scores.apply(lambda s: s.between(1, 5)).all().all():
        raise InputError("methods.csv: every criterion score must be between 1 and 5")
    if not methods[CAPABILITIES].isin([0, 1]).all().all():
        raise InputError("methods.csv: capability flags must be 0 or 1")
    if methods["method_id"].duplicated().any():
        raise InputError("methods.csv: method_id must be unique")

    for _, row in needs.iterrows():
        if row["required_capability"] not in CAPABILITIES:
            raise InputError(f"needs.csv: unknown capability '{row['required_capability']}'")
        _check_weights(row[CRITERIA].astype(float), f"needs.csv ({row['need_id']})")
        if methods[row["required_capability"]].sum() == 0:
            raise InputError(f"needs.csv: no method offers '{row['required_capability']}'")

    return Inputs(criteria, methods, needs, vendors)


def overall_ranking(inputs: Inputs) -> pd.DataFrame:
    """Weighted score per method using the global criteria weights, best first."""
    weights = inputs.criteria.set_index("criterion_id")["weight"]
    out = inputs.methods[["method_id", "method", *CRITERIA]].copy()
    out["weighted_score"] = (out[CRITERIA] * weights[CRITERIA].values).sum(axis=1).round(3)
    out = out.sort_values("weighted_score", ascending=False).reset_index(drop=True)
    out.insert(0, "rank", range(1, len(out) + 1))
    return out


def decision_matrix(inputs: Inputs) -> pd.DataFrame:
    """Need x method fit scores; methods lacking the required capability score 0."""
    rows = []
    for _, need in inputs.needs.iterrows():
        weights = need[CRITERIA].astype(float).values
        row = {"need_id": need["need_id"], "customer_need": need["customer_need"]}
        for _, m in inputs.methods.iterrows():
            eligible = int(m[need["required_capability"]]) == 1
            score = float((m[CRITERIA].astype(float).values * weights).sum()) if eligible else 0.0
            row[m["method_id"]] = round(score, 3)
        rows.append(row)
    return pd.DataFrame(rows)


def recommendations(inputs: Inputs) -> pd.DataFrame:
    """Best method (and runner-up) for each customer need."""
    matrix = decision_matrix(inputs)
    names = inputs.methods.set_index("method_id")["method"]
    method_ids = list(inputs.methods["method_id"])
    out = []
    for _, row in matrix.iterrows():
        ranked = sorted(method_ids, key=lambda m: row[m], reverse=True)
        best, second = ranked[0], ranked[1]
        out.append({
            "need_id": row["need_id"],
            "customer_need": row["customer_need"],
            "recommended_method": names[best],
            "fit_score": row[best],
            "runner_up": names[second] if row[second] > 0 else "-",
            "runner_up_score": row[second],
        })
    return pd.DataFrame(out)
