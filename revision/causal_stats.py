#!/usr/bin/env python3
"""Summarise the causal (no-look-ahead) 80-day re-run.

Reads ``output/causal/causal80.csv`` and writes ``revision/causal_stats.json``
plus a compact markdown table.  Mirrors the definitions used in
``revision/build_numbers.py`` so the robustness numbers are comparable with the
centred-scenario ladder: paired t interval, Wilcoxon p, d_z, daily ratio mean,
aggregate ratio, and the settlement decomposition.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "code" / "study_a_reproducible" / "output" / "causal" / "causal80.csv"
OUT = Path(__file__).resolve().parent
RUNGS = ["B0", "B1", "B2", "B3", "B4"]

df = pd.read_csv(CSV)
df = df[df.optimal.astype(bool)].copy()
piv = df.pivot_table(index="day", columns="model",
                     values="expected_profit_net_eur", aggfunc="first")
res = df.pivot_table(index="day", columns="model",
                     values="reserve_revenue_eur", aggfunc="first")

N: dict = {"n_days": int(len(piv)), "n_rows": int(len(df)),
           "K": int(df.K.iloc[0]), "alpha": float(df.alpha.iloc[0])}

for r in RUNGS:
    x = df[df.model == r]
    N[f"{r}_mean"] = float(x.expected_profit_net_eur.mean())
    N[f"{r}_sd"] = float(x.expected_profit_net_eur.std(ddof=1))
    N[f"{r}_cvar"] = float(x.cvar_eur.mean())
    N[f"{r}_res_rev"] = float(x.reserve_revenue_eur.mean())
    for col, key in [("da_revenue_eur", "da"), ("imbalance_cost_eur", "imb"),
                     ("gas_eur", "gas"), ("degradation_cost_eur", "deg")]:
        N[f"{r}_{key}"] = float(x[col].mean())
    N[f"{r}_slack"] = -float(x.network_violation_cost_eur.mean())

for a, b in zip(RUNGS[:-1], RUNGS[1:]):
    d = (piv[b] - piv[a]).dropna()
    n = len(d)
    se = d.std(ddof=1) / np.sqrt(n)
    tc = stats.t.ppf(0.975, n - 1)
    key = f"{a}_{b}"
    N[f"{key}_mean"] = float(d.mean())
    N[f"{key}_sd"] = float(d.std(ddof=1))
    N[f"{key}_ci_lo"] = float(d.mean() - tc * se)
    N[f"{key}_ci_hi"] = float(d.mean() + tc * se)
    N[f"{key}_p"] = float(2 * stats.t.sf(abs(d.mean() / se), n - 1))
    N[f"{key}_wp"] = float(stats.wilcoxon(d).pvalue)
    N[f"{key}_dz"] = float(d.mean() / d.std(ddof=1))
    N[f"{key}_fracpos"] = float((d > 0).mean())

for r in ["B2", "B3", "B4"]:
    d = (piv[r] - piv["B1"]).dropna()
    rent = res[r].reindex(d.index)
    ratio = d / rent.replace(0, np.nan)
    N[f"{r}_delta"] = float(d.mean())
    N[f"{r}_rrr_mean"] = float(ratio.mean())
    N[f"{r}_rrr_median"] = float(ratio.median())
    N[f"{r}_rrr_agg"] = float(d.sum() / rent.sum())
    N[f"{r}_rrr_lo"] = float(ratio.quantile(0.10))
    N[f"{r}_rrr_hi"] = float(ratio.quantile(0.90))
    N[f"{r}_rrr_min"] = float(ratio.min())
    N[f"{r}_rrr_max"] = float(ratio.max())
    N[f"{r}_neg_days"] = int((d < 0).sum())
    N[f"{r}_haircut"] = float(1 - d.sum() / rent.sum())

# Component deltas B1 -> B4, same identity as Table IV.
for key in ["da", "imb", "gas", "deg", "slack", "res_rev"]:
    N[f"d_{key}"] = float(N[f"B4_{key}"] - N[f"B1_{key}"])
N["d_check"] = float(N["d_res_rev"] + N["d_da"] + N["d_imb"]
                     + N["d_gas"] + N["d_deg"] + N["d_slack"])

# Stability of the daily ratio across season / year / quantile.
meta = df.drop_duplicates("day").set_index("day")
for r in ["B2", "B3", "B4"]:
    d = (piv[r] - piv["B1"])
    ratio = (d / res[r].replace(0, np.nan)).to_frame("rrr").join(meta[["season", "year", "quantile"]])
    for col in ["season", "year", "quantile"]:
        g = ratio.groupby(col)["rrr"].mean()
        N[f"{r}_{col}_min"] = float(g.min())
        N[f"{r}_{col}_max"] = float(g.max())

(OUT / "causal_stats.json").write_text(json.dumps(N, indent=2), encoding="utf-8")

print(f"days={N['n_days']} rows={N['n_rows']} K={N['K']} alpha={N['alpha']}")
for r in RUNGS:
    print(f"{r} mean={N[f'{r}_mean']:.2f} sd={N[f'{r}_sd']:.2f} "
          f"cvar={N[f'{r}_cvar']:.2f} res={N[f'{r}_res_rev']:.2f}")
for r in ["B2", "B3", "B4"]:
    print(f"{r} delta={N[f'{r}_delta']:.2f} rrr_mean={N[f'{r}_rrr_mean']*100:.1f}% "
          f"rrr_agg={N[f'{r}_rrr_agg']*100:.1f}% median={N[f'{r}_rrr_median']*100:.1f}% "
          f"neg={N[f'{r}_neg_days']}")
print("B0_B1", round(N["B0_B1_mean"], 2), round(N["B0_B1_ci_lo"], 2),
      round(N["B0_B1_ci_hi"], 2), "p", N["B0_B1_p"])
print("B1_B4 check", round(N["d_check"], 2), "delta", round(N["B4_delta"], 2))
