#!/usr/bin/env python3
"""Scenario-seed dispersion for the B4 rung on the eight-day robustness subset.

The archived panel uses one date-derived seed per day.  This script re-solves
B4 on the same eight days with 20 independent seed offsets, holding K, alpha,
prices, and aging fixed.  It reports between-seed and between-day dispersion
separately, plus the induced RRR interval against the archived B1 plan.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "code" / "study_a_reproducible"))

from data_loader import build_scenario_panel as build_panel
from market_grid_model import MarketGridModel, load_ieee33_network
from run_robustness import balanced_days
from run_unified_multiday import NETWORK, load_days

OUT = ROOT / "revision" / "seeds"
UNIFIED = ROOT / "code" / "study_a_reproducible" / "output" / "unified" / "multiday80.csv"


def path(offset: int, day: str) -> Path:
    return OUT / f"s{offset:02d}_{day}.json"


def solve(job: dict) -> dict:
    p = path(job["offset"], job["day"]["day"])
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    cfg = yaml.safe_load((ROOT / "code" / "study_a_reproducible" / "config.yaml").read_text(encoding="utf-8"))
    cfg["cvar"]["K"] = job["K"]
    cfg["cvar"]["alpha"] = job["alpha"]
    network = load_ieee33_network(str(NETWORK))
    d = job["day"]
    k = job["scaling"]
    load = d["load"] * k["k_load"]
    pv = d["pv"] * k["k_pv"]
    wind = d["wind"] * k["k_wind"]
    base = int(hashlib.sha256(d["day"].encode()).hexdigest()[:8], 16) % 100000
    seed = (base + job["offset"]) % 100000
    scen = build_panel(24, job["K"], seed=seed, da_profile=d["da"],
                       load_profile=load, pv_profile=pv, wind_profile=wind)
    model = MarketGridModel(cfg, network, scen, base_price=d["da"])
    model.beta = 0.05
    model.deg_c = 12.0
    model.res_sold = 1.5
    model.res_dn_sold = 1.5
    model.build(mode="M4")
    model.solve(seed=seed, tee=False, lexicographic=False)
    r = model.extract()
    row = {
        "offset": job["offset"], "day": d["day"], "seed": seed,
        "profit": float(r["expected_profit_net_eur"]),
        "reserve_revenue": float(r["reserve_revenue_eur"]),
        "solve_s": float(r["solve_time_s"]), "optimal": bool(model.is_optimal()),
    }
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(row), encoding="utf-8")
    return row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--limit", type=int, default=8)
    ap.add_argument("--K", type=int, default=50)
    ap.add_argument("--alpha", type=float, default=0.90)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    days = balanced_days()[: args.limit]
    all_days = load_days()
    scaling = {
        "k_load": 4.2 / max(float(d["load"].max()) for d in all_days),
        "k_pv": 4.0 / max(float(d["pv"].max()) for d in all_days),
        "k_wind": 2.0 / max(float(d["wind"].max()) for d in all_days),
    }
    jobs = [{"offset": s, "day": d, "K": args.K, "alpha": args.alpha,
             "scaling": scaling} for s in range(args.seeds) for d in days]
    print(f"{len(jobs)} jobs, {len(days)} days, {args.seeds} seeds", flush=True)

    with Pool(processes=args.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(solve, jobs)):
            print(f"[{i+1}/{len(jobs)}] seed={r['offset']} {r['day']} "
                  f"profit={r['profit']:.1f} t={r['solve_s']:.0f}s", flush=True)

    rows = [json.loads(path(j["offset"], j["day"]["day"]).read_text(encoding="utf-8"))
            for j in jobs if path(j["offset"], j["day"]["day"]).exists()]
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "seed_dispersion.csv", index=False)

    piv = df.pivot(index="day", columns="offset", values="profit")
    seed_means = piv.mean(axis=0)
    day_means = piv.mean(axis=1)
    n_seed = len(seed_means)
    tcrit = float(pd.Series([2.093]).iloc[0]) if n_seed == 20 else 2.262
    between_seed_sd = float(seed_means.std(ddof=1))
    within_day_sd = float(piv.std(axis=1, ddof=1).mean())
    between_day_sd = float(day_means.std(ddof=1))

    # RRR dispersion against the archived B1 plan on the same days.
    main = pd.read_csv(UNIFIED)
    b1 = main[main["model"] == "B1"].set_index("day")["expected_profit_net_eur"]
    rrr = {}
    for s in piv.columns:
        days_s = piv.index
        delta = piv[s] - b1.reindex(days_s)
        rent = df[df["offset"] == s].set_index("day")["reserve_revenue"].reindex(days_s)
        rrr[s] = float((delta / rent.replace(0, np.nan)).mean())

    out = {
        "n_days": int(len(days)),
        "n_seeds": n_seed,
        "K": args.K,
        "alpha": args.alpha,
        "mean_B4": float(df["profit"].mean()),
        "seed_mean_min": float(seed_means.min()),
        "seed_mean_max": float(seed_means.max()),
        "between_seed_sd": between_seed_sd,
        "between_seed_ci95": [float(seed_means.mean() - tcrit * between_seed_sd / np.sqrt(n_seed)),
                              float(seed_means.mean() + tcrit * between_seed_sd / np.sqrt(n_seed))],
        "within_day_sd_mean": within_day_sd,
        "between_day_sd": between_day_sd,
        "seed_effect_max_abs": float((seed_means - seed_means.mean()).abs().max()),
        "rrr_mean": float(np.mean(list(rrr.values()))),
        "rrr_min": float(np.min(list(rrr.values()))),
        "rrr_max": float(np.max(list(rrr.values()))),
        "rrr_sd": float(np.std(list(rrr.values()), ddof=1)),
        "days": [d["day"] for d in days],
    }
    (OUT / "seed_dispersion_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
