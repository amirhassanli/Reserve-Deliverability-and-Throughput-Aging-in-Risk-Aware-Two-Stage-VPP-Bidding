#!/usr/bin/env python3
"""causal_scenarios.py - no-look-ahead scenario panel for the 80-day study.

The archived 80-day panel is stratified over 2021-2025.  The original scenario
generator centres each day's errors on that day's realised profile, which makes
the evaluation in-sample.  This module replaces the centre with a persistence
forecast (the previous calendar day) and draws residual blocks only from days
strictly before the delivery day:

    y_hat_D(t) = y_{D-1}(t)
    e_d(t)     = y_d(t) - y_{d-1}(t),  d < D
    y_s(t)     = y_hat_D(t) + e_{d_s}(t)

The same block index is used for all four series in the joint panel, so the
empirical cross-variable dependence and the within-day shape are preserved.
The independent panel draws one index per series.  No delivery-day information
enters the scenario centre or the residual pool.

The parquet is hourly and complete; the function works on the same scaled
profiles used by ``run_unified_multiday.py``.
"""
from __future__ import annotations

import hashlib
from typing import Dict, List, Sequence

import numpy as np

SERIES = ("price", "load", "pv", "wind")
PRICE_FLOOR = -300.0
LOAD_FLOOR_FRAC = 0.25


def _stable_seed(day: str, seed: int, joint: bool) -> int:
    h = hashlib.sha256(f"{day}|{seed}|{int(joint)}".encode()).hexdigest()
    return int(h[:8], 16) % (2**32)


def _arrays(d: dict, scaling: dict) -> Dict[str, np.ndarray]:
    return {
        "price": np.asarray(d["da"], float),
        "load": np.asarray(d["load"], float) * scaling["k_load"],
        "pv": np.asarray(d["pv"], float) * scaling["k_pv"],
        "wind": np.asarray(d["wind"], float) * scaling["k_wind"],
    }


def build_causal_scenarios(
    target_day: str,
    days: Sequence[dict],
    scaling: dict,
    K: int = 50,
    W: int = 21,
    seed: int = 42,
    joint: bool = True,
) -> tuple[List[Dict[str, np.ndarray]], dict]:
    """Build K causal scenarios for ``target_day``.

    ``days`` must be the full ordered daily panel, not the 80-day selection.
    The residual pool is the W calendar days immediately before ``target_day``.
    Early January 2021 has fewer than W prior days; the available pool is used
    as long as it has at least three days.  This is recorded in the metadata.
    """
    order = [d["day"] for d in days]
    i = order.index(target_day)
    if i < 2:
        raise ValueError(f"{target_day} has only {i} prior days")

    train = days[max(1, i - W):i]
    if len(train) < 3:
        raise ValueError(f"{target_day} has only {len(train)} usable residual days")

    forecast = _arrays(days[i - 1], scaling)
    residual: Dict[str, Dict[str, np.ndarray]] = {}
    for d in train:
        j = order.index(d["day"])
        cur = _arrays(d, scaling)
        prev = _arrays(days[j - 1], scaling)
        residual[d["day"]] = {s: cur[s] - prev[s] for s in SERIES}

    rng = np.random.default_rng(_stable_seed(target_day, seed, joint))
    scen: List[Dict[str, np.ndarray]] = []
    train_names = [d["day"] for d in train]
    for _ in range(K):
        d_all = train_names[int(rng.integers(0, len(train_names)))]
        out: Dict[str, np.ndarray] = {}
        for s in SERIES:
            if joint:
                dd = d_all
            else:
                dd = train_names[int(rng.integers(0, len(train_names)))]
            out[s] = forecast[s] + residual[dd][s]
        out["price"] = np.maximum(out["price"], PRICE_FLOOR)
        out["load"] = np.maximum(out["load"], LOAD_FLOOR_FRAC * 4.2)
        out["pv"] = np.maximum(out["pv"], 0.0)
        out["wind"] = np.maximum(out["wind"], 0.0)
        scen.append(out)

    meta = {
        "day": target_day,
        "K": K,
        "W": W,
        "seed": seed,
        "joint": joint,
        "n_train": len(train),
        "train_first": train[0]["day"],
        "train_last": train[-1]["day"],
        "forecast_day": days[i - 1]["day"],
    }
    return scen, meta


def scenario_diagnostics(scen: List[Dict[str, np.ndarray]]) -> dict:
    """Cheap diagnostics that show the scenario panel is not degenerate."""
    p = np.array([s["price"] for s in scen])
    l = np.array([s["load"] for s in scen])
    v = np.array([s["pv"] for s in scen])
    w = np.array([s["wind"] for s in scen])
    return {
        "price_mean": float(p.mean()),
        "price_sd": float(p.std()),
        "price_p05": float(np.quantile(p, 0.05)),
        "price_p95": float(np.quantile(p, 0.95)),
        "load_mean": float(l.mean()),
        "pv_mean": float(v.mean()),
        "wind_mean": float(w.mean()),
        "price_negative_fraction": float((p < 0).mean()),
        "load_cv": float(l.std() / max(l.mean(), 1e-9)),
        "pv_cv": float(v.std() / max(v.mean(), 1e-9)),
        "wind_cv": float(w.std() / max(w.mean(), 1e-9)),
    }
