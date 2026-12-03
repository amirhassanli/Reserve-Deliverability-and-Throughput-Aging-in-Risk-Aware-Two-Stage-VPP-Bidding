#!/usr/bin/env python3
"""Fuel-price sensitivity for the B1/B4 pair on the shared 20-day subset.

Gas cost is fixed at 68 EUR/MWh in the archived panel.  This script re-solves
the energy-only-risk rung (B1) and the full rung (B4) at 30, 68, and 150
EUR/MWh, holding scenarios, K, alpha, reserve prices, and aging fixed.  The
purpose is to bound the fuel-price channel, not to reconstruct TTF or EU ETS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code" / "study_a_reproducible"))

from data_loader import build_scenario_panel as build_panel
from market_grid_model import MarketGridModel, load_ieee33_network
from run_unified_multiday import NETWORK, load_days, select_days

OUT = ROOT / "revision" / "fuel"
GASES = [30.0, 68.0, 150.0]
MODELS = {
    "B1": {"beta": 0.05, "res": 0.0, "mode": "M1"},
    "B4": {"beta": 0.05, "res": 1.5, "mode": "M4"},
}


def panel_days() -> list[dict]:
    days = select_days(load_days(), 4)
    return [d for i, d in enumerate(days) if i % 4 == 0]


def path(gas: float, day: str, model: str) -> Path:
    return OUT / f"g{int(gas):03d}_{day}_{model}.json"


def solve(job: dict) -> dict:
    p = path(job["gas"], job["day"]["day"], job["model"])
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    cfg = yaml.safe_load((ROOT / "code" / "study_a_reproducible" / "config.yaml").read_text(encoding="utf-8"))
    cfg["cvar"]["K"] = 50
    cfg["cvar"]["alpha"] = 0.90
    cfg["plant"]["gas_cost_eur_mwh"] = job["gas"]
    network = load_ieee33_network(str(NETWORK))
    d = job["day"]
    k = job["scaling"]
    load = d["load"] * k["k_load"]
    pv = d["pv"] * k["k_pv"]
    wind = d["wind"] * k["k_wind"]
    seed = int(hashlib.sha256(d["day"].encode()).hexdigest()[:8], 16) % 100000
    scen = build_panel(24, 50, seed=seed, da_profile=d["da"],
                       load_profile=load, pv_profile=pv, wind_profile=wind)
    m = MODELS[job["model"]]
    model = MarketGridModel(cfg, network, scen, base_price=d["da"])
    model.beta = m["beta"]
    model.deg_c = 12.0
    model.res_sold = m["res"]
    model.res_dn_sold = m["res"]
    model.build(mode=m["mode"])
    model.solve(seed=seed, tee=False, lexicographic=False)
    r = model.extract()
    row = {
        "gas": job["gas"], "day": d["day"], "model": job["model"],
        "profit": float(r["expected_profit_net_eur"]),
        "reserve_revenue": float(r["reserve_revenue_eur"]),
        "solve_s": float(r["solve_time_s"]), "optimal": bool(model.is_optimal()),
    }
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(row), encoding="utf-8")
    return row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    days = panel_days()
    all_days = load_days()
    scaling = {
        "k_load": 4.2 / max(float(d["load"].max()) for d in all_days),
        "k_pv": 4.0 / max(float(d["pv"].max()) for d in all_days),
        "k_wind": 2.0 / max(float(d["wind"].max()) for d in all_days),
    }
    jobs = [{"gas": g, "day": d, "model": m, "scaling": scaling}
            for g in GASES for d in days for m in MODELS]
    print(f"{len(jobs)} jobs", flush=True)
    with Pool(processes=args.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(solve, jobs)):
            print(f"[{i+1}/{len(jobs)}] gas={r['gas']} {r['day']} {r['model']} "
                  f"profit={r['profit']:.1f} t={r['solve_s']:.0f}s", flush=True)

    rows = [json.loads(path(j["gas"], j["day"]["day"], j["model"]).read_text(encoding="utf-8"))
            for j in jobs if path(j["gas"], j["day"]["day"], j["model"]).exists()]
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "fuel_sensitivity.csv", index=False)

    piv = df.pivot_table(index=["gas", "day"], columns="model",
                         values="profit", aggfunc="first").reset_index()
    piv["delta_B4_B1"] = piv["B4"] - piv["B1"]
    summary = {"n_days": int(piv["day"].nunique()), "gas_prices": GASES}
    for g in GASES:
        s = piv[piv["gas"] == g]
        summary[f"mean_B1_g{int(g)}"] = float(s["B1"].mean())
        summary[f"mean_B4_g{int(g)}"] = float(s["B4"].mean())
        summary[f"delta_B4_B1_g{int(g)}"] = float(s["delta_B4_B1"].mean())
    for g in (30.0, 150.0):
        summary[f"B4_change_vs_68_g{int(g)}"] = float(
            piv[piv["gas"] == g]["B4"].mean() - piv[piv["gas"] == 68.0]["B4"].mean())
        summary[f"delta_change_vs_68_g{int(g)}"] = float(
            piv[piv["gas"] == g]["delta_B4_B1"].mean()
            - piv[piv["gas"] == 68.0]["delta_B4_B1"].mean())
    (OUT / "fuel_sensitivity_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
