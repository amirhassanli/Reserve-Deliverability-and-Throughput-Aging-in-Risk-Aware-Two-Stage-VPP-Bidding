#!/usr/bin/env python3
"""Order-dependence cells for the 20-day sensitivity subset.

The main ladder is sequential.  This script fills the missing cells of a
2 x 2 x 2 design over three binary components:

    C = CVaR at beta = 0.05          (0 / 1)
    R = two-sided reserve, 1.5 MW    (0 / 1)
    N = LinDistFlow network rung     (0 / 1)

Eight cells are needed.  Five already exist in the main 80-day panel
(000, 100, 110, 111 and the one-sided 110 variant is not used here); this
script solves the four missing cells on the same 20-day subset used by the
dependence and risk-weight experiments:

    010  reserve only, no CVaR, no network
    001  network only, no CVaR, no reserve
    101  CVaR + network, no reserve
    011  reserve + network, no CVaR

All settings (days, scaling, seeds, K = 50, alpha = 0.90, 12 EUR/MWh aging)
match revision/run_revision_extras.py.  Output is resumable per cell-day.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code" / "study_a_reproducible"))

from data_loader import build_scenario_panel
from market_grid_model import MarketGridModel, load_ieee33_network
from run_unified_multiday import HERE, NETWORK, load_days, select_days

OUT = ROOT / "revision" / "interactions"

# cell -> (beta, reserve MW, mode)
CELLS = {
    "R_only": (0.00, 1.5, "M3"),
    "N_only": (0.00, 0.0, "M4"),
    "C_N":    (0.05, 0.0, "M4"),
    "R_N":    (0.00, 1.5, "M4"),
}


def panel_days() -> list[dict]:
    days = select_days(load_days(), 4)
    return [d for i, d in enumerate(days) if i % 4 == 0]  # 20 days


def make_tasks() -> list[dict]:
    return [{"cell": c, "day": d["day"]}
            for c in CELLS for d in panel_days()]


def task_path(t: dict) -> Path:
    return OUT / f"{t['cell']}_{t['day']}.json"


def run_task(t: dict) -> dict:
    p = task_path(t)
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))

    meta = json.loads((HERE / "output" / "unified" / "eval_days.json").read_text(encoding="utf-8"))
    scaling = meta["scaling"]
    day = {d["day"]: d for d in panel_days()}[t["day"]]

    cfg = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    cfg["cvar"]["K"] = 50
    cfg["cvar"]["alpha"] = 0.90

    beta, res, mode = CELLS[t["cell"]]
    network = load_ieee33_network(str(NETWORK))
    load = day["load"] * scaling["k_load"]
    pv = day["pv"] * scaling["k_pv"]
    wind = day["wind"] * scaling["k_wind"]
    seed = int(hashlib.sha256(day["day"].encode()).hexdigest()[:8], 16) % 100000
    scen = build_scenario_panel(24, 50, seed=seed, da_profile=day["da"],
                                load_profile=load, pv_profile=pv,
                                wind_profile=wind, joint=True)

    model = MarketGridModel(cfg, network, scen, base_price=day["da"])
    model.beta = beta
    model.deg_c = 12.0
    model.res_sold = res
    model.res_dn_sold = res
    model.build(mode=mode)
    model.solve(seed=seed, tee=False, lexicographic=False)
    r = model.extract()

    row = {
        "cell": t["cell"], "day": day["day"], "season": day["season"],
        "year": day["year"], "beta": beta, "reserve_mw": res, "mode": mode,
        "K": 50, "alpha": 0.90,
        "profit": float(r["expected_profit_net_eur"]),
        "profit_mean": float(r["expected_profit_eur"]),
        "cvar": float(r["cvar_eur"]),
        "da_rev": float(r["da_revenue_eur"]),
        "res_rev": float(r["reserve_revenue_eur"]),
        "imb": float(r["imbalance_cost_eur"]),
        "deg": float(r["degradation_cost_eur"]),
        "gas": float(r["gas_eur"]),
        "r_up": float(r["r_up_mwh"]),
        "r_dn": float(r["r_dn_mwh"]),
        "v_slack": float(r["v_slack_total_pu2"]),
        "vmin": float(r["vmin_pu"]) if r.get("vmin_pu") is not None else None,
        "vmax": float(r["vmax_pu"]) if r.get("vmax_pu") is not None else None,
        "solve_s": float(r["solve_time_s"]),
        "optimal": bool(r["optimal"]),
        "termination": str(model.results.solver.termination_condition),
    }
    p.write_text(json.dumps(row), encoding="utf-8")
    return row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    tasks = make_tasks()
    if args.limit:
        tasks = tasks[: args.limit]
    print(f"{len(tasks)} tasks", flush=True)

    if args.workers <= 1:
        for i, t in enumerate(tasks):
            r = run_task(t)
            print(f"[{i+1}/{len(tasks)}] {r['cell']} {r['day']} "
                  f"profit={r['profit']:.1f} t={r['solve_s']:.0f}s", flush=True)
    else:
        with Pool(processes=args.workers) as pool:
            for i, r in enumerate(pool.imap_unordered(run_task, tasks)):
                print(f"[{i+1}/{len(tasks)}] {r['cell']} {r['day']} "
                      f"profit={r['profit']:.1f} t={r['solve_s']:.0f}s", flush=True)

    rows = [json.loads(task_path(t).read_text(encoding="utf-8"))
            for t in make_tasks() if task_path(t).exists()]
    pd.DataFrame(rows).to_csv(OUT / "interactions.csv", index=False)
    print(pd.DataFrame(rows).groupby("cell").profit.mean().round(2).to_string())
    print(f"wrote {OUT / 'interactions.csv'}")


if __name__ == "__main__":
    main()
