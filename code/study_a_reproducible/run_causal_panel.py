#!/usr/bin/env python3
"""run_causal_panel.py - no-look-ahead re-run of the 80-day Study A panel.

This is the causal counterpart of ``run_unified_multiday.py``.  It keeps the
same days, plant, network, rungs, K, alpha, and solver, but replaces the
realised-profile-centred scenario generator with the persistence/residual-block
generator in ``causal_scenarios.py``.  Every delivery day is solved from
information available before that day: the previous calendar day's profile and
residual blocks drawn only from earlier calendar days.

Outputs go to ``output/causal`` so the archived in-sample panel is untouched.

Usage:
    python run_causal_panel.py --K 50 --alpha 0.90 --workers 6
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

from causal_scenarios import build_causal_scenarios, scenario_diagnostics
from run_unified_multiday import RUNGS, load_days, select_days

HERE = Path(__file__).resolve().parent
OUT = HERE / "output" / "causal"
DAYDIR = OUT / "days"
NETWORK = None  # embedded IEEE 33-bus fallback, same as the archived panel


def _day_path(day: str) -> Path:
    return DAYDIR / f"{day}.json"


def solve_day(job: dict) -> dict:
    from market_grid_model import MarketGridModel, load_ieee33_network

    d = job["day"]
    out_path = _day_path(d["day"])
    if out_path.exists() and not job.get("force"):
        return {"day": d["day"], "skipped": True, "rows": 0}

    cfg = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    cfg["cvar"]["K"] = job["K"]
    cfg["cvar"]["alpha"] = job["alpha"]
    network = load_ieee33_network(NETWORK)

    scen, meta = build_causal_scenarios(
        d["day"], job["history"], job["scaling"],
        K=job["K"], W=job["W"], seed=job["seed"], joint=True,
    )

    rows = []
    for name, f in RUNGS.items():
        model = MarketGridModel(cfg, network, scen, base_price=d["da"])
        model.beta = f["beta"]
        model.deg_c = f["deg_c"]
        model.res_sold = f["res_sold"]
        model.res_dn_sold = f["res_dn_sold"]
        model.build(mode=f["mode"])
        model.solve(seed=job["seed"], tee=False, lexicographic=False)
        r = model.extract()
        r.update({
            "day": d["day"], "year": d["year"], "season": d["season"],
            "quantile": d["quantile"], "day_index": job["index"], "model": name,
            "K": job["K"], "alpha": job["alpha"], "seed": job["seed"],
            "optimal": model.is_optimal(),
            "load_mw_mean": float(np.mean([s["load"] for s in scen])),
            "pv_mw_mean": float(np.mean([s["pv"] for s in scen])),
            "wind_mw_mean": float(np.mean([s["wind"] for s in scen])),
            "da_mean": float(d["da"].mean()),
            "da_min": float(d["da"].min()), "da_max": float(d["da"].max()),
            "n_train": meta["n_train"],
            "train_first": meta["train_first"], "train_last": meta["train_last"],
        })
        r.update({f"scen_{k}": v for k, v in scenario_diagnostics(scen).items()})
        for key in ("p_da_mwh", "r_up_mw", "r_dn_mw", "scenario_settlement"):
            r.pop(key, None)
        rows.append(r)
        print(f"[{job['index']+1}/{job['n']}] {d['day']} {d['season']} "
              f"q{d['quantile']:.2f} {name}: profit={r['expected_profit_eur']:.2f} "
              f"cvar={r['cvar_eur']:.2f} slack={r['v_slack_total_pu2']:.4f} "
              f"t={r['solve_time_s']:.1f}s", flush=True)

    tmp = out_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps({"day": d["day"], "rows": rows, "meta": meta}),
                   encoding="utf-8")
    tmp.replace(out_path)
    return {"day": d["day"], "skipped": False, "rows": len(rows)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--K", type=int, default=50)
    ap.add_argument("--alpha", type=float, default=0.90)
    ap.add_argument("--per", type=int, default=4)
    ap.add_argument("--W", type=int, default=21)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--tag", default="causal80")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    days = load_days()
    picked = select_days(days, args.per)
    if args.limit:
        picked = picked[: args.limit]

    # Fixed physical scaling, identical to the archived panel.
    load_peak = max(float(d["load"].max()) for d in days)
    pv_peak = max(float(d["pv"].max()) for d in days)
    wind_peak = max(float(d["wind"].max()) for d in days)
    scaling = {"load_peak_mw": 4.2, "pv_peak_mw": 4.0, "wind_peak_mw": 2.0,
               "k_load": 4.2 / load_peak, "k_pv": 4.0 / pv_peak,
               "k_wind": 2.0 / wind_peak}

    OUT.mkdir(parents=True, exist_ok=True)
    DAYDIR.mkdir(parents=True, exist_ok=True)
    (OUT / "eval_days.json").write_text(json.dumps({
        "K": args.K, "alpha": args.alpha, "W": args.W, "seed": args.seed,
        "panel": "data/processed/germany_2021_2025_hourly.parquet",
        "scaling": scaling,
        "days": [{k: d[k] for k in ("day", "year", "season", "mean_da", "quantile")}
                 for d in picked],
    }, indent=2), encoding="utf-8")

    jobs = [{"day": d, "index": i, "n": len(picked), "K": args.K,
             "alpha": args.alpha, "W": args.W, "seed": args.seed,
             "scaling": scaling, "history": days, "force": args.force}
            for i, d in enumerate(picked)]

    if args.workers > 1:
        with Pool(processes=args.workers) as pool:
            for res in pool.imap_unordered(solve_day, jobs):
                print(f"  done {res['day']} rows={res['rows']}", flush=True)
    else:
        for job in jobs:
            solve_day(job)

    rows = []
    for d in picked:
        p = _day_path(d["day"])
        if p.exists():
            rows.extend(json.loads(p.read_text(encoding="utf-8"))["rows"])
    if not rows:
        print("no rows")
        return 1

    df = pd.DataFrame(rows).sort_values(["day_index", "model"])
    csv_path = OUT / f"{args.tag}.csv"
    df.to_csv(csv_path, index=False)

    # Paired summary against B1 on the same day, plus the in-sample benchmark.
    piv = df.pivot_table(index="day", columns="model",
                         values="expected_profit_net_eur", aggfunc="first")
    res = df.pivot_table(index="day", columns="model",
                         values="reserve_revenue_eur", aggfunc="first")
    summary = {"tag": args.tag, "K": args.K, "alpha": args.alpha, "W": args.W,
               "seed": args.seed, "n_days": int(len(piv)), "n_rows": int(len(df))}
    for mode in ("B0", "B1", "B2", "B3", "B4"):
        if mode in piv:
            summary[f"mean_{mode}"] = float(piv[mode].mean())
    for mode in ("B2", "B3", "B4"):
        if mode in piv and mode in res:
            dlt = piv[mode] - piv["B1"]
            rent = res[mode].replace(0, np.nan)
            summary[f"delta_{mode}_vs_B1"] = float(dlt.mean())
            summary[f"rrr_{mode}"] = float((dlt / rent).mean())
            summary[f"rrr_{mode}_aggregate"] = float(dlt.sum() / rent.sum())
    summary["B3_to_B4"] = float((piv["B4"] - piv["B3"]).mean())
    (OUT / f"{args.tag}_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"wrote {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
