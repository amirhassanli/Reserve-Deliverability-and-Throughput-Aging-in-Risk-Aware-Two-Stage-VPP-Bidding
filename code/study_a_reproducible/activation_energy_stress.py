#!/usr/bin/env python3
"""activation_energy_stress.py - bounded activation-energy stress for the OOS audit.

The main model prices reserve as a capacity product.  This script adds a
transparent, deliberately pessimistic stress test on the 61-day out-of-sample
window:

  * one full upward activation of the 0.5 MW contract for one hour, at the
    day's peak-load hour;
  * the activated energy is paid at the observed average aFRR energy price for
    that hour (the archive does not identify the plant's own bid, so the
    day's minimum up price is also reported as a lower bound);
  * the discharged energy is charged at the day-ahead price of the activation
    hour (the arbitrage margin it displaces), and the same energy is bought
    back at the day's cheapest day-ahead hour with a 0.95 one-way efficiency;
  * the 12 EUR/MWh throughput aging charge is applied to both the discharged
    and the recharged energy.

It is an event stress test, not a probability-weighted activation model:
activation frequency and duration are not observed in the archive.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PANEL = HERE / "output" / "v2" / "panel_hourly.csv"
OOS = HERE / "output" / "v2" / "rolling_oos_2026.csv"
OUT = HERE / "output" / "v2" / "activation_energy_stress.json"

CONTRACT_MW = 0.5
TAU_H = 1.0
ETA = 0.95
DEG_EUR_MWH = 12.0


def main() -> int:
    p = pd.read_csv(PANEL)
    oos = pd.read_csv(OOS)
    oos = oos[oos["settled"] == True].copy()

    rent = (oos.pivot_table(index="day", columns="mode",
                            values="settled_reserve_revenue_eur", aggfunc="first"))
    days = sorted(set(p["day"]) & set(rent.index))
    p = p[p["day"].isin(days)].copy()

    rows = []
    for day, g in p.groupby("day"):
        g = g.sort_values("hour")
        load = g["load_mw"].to_numpy(float)
        da = g["da_price"].to_numpy(float)
        e_up = g["afrr_energy_up"].fillna(0.0).to_numpy(float)
        h_act = int(np.argmax(load))
        order = np.argsort(da)
        h_rech = int(order[0] if order[0] != h_act else order[1])

        e_act = CONTRACT_MW * TAU_H
        e_rech = e_act / (ETA * ETA)
        revenue = float(e_up[h_act] * e_act)
        revenue_floor = float(np.min(e_up) * e_act)
        # Alternative settlement convention: activation energy at realised reBAP.
        rebap = float(g["rebap"].iloc[h_act] * e_act)
        foregone_da = float(da[h_act] * e_act)
        recharge = float(da[h_rech] * e_rech)
        aging = float(DEG_EUR_MWH * (e_act + e_rech))
        net_cost = foregone_da + recharge + aging - revenue
        net_cost_floor = foregone_da + recharge + aging - revenue_floor
        net_cost_rebap = foregone_da + recharge + aging - rebap

        rows.append({
            "day": day,
            "hour_activation": h_act,
            "hour_recharge": h_rech,
            "afrr_energy_up_eur_mwh": float(e_up[h_act]),
            "afrr_energy_up_min_eur_mwh": float(np.min(e_up)),
            "rebap_activation_eur_mwh": rebap / e_act,
            "da_activation_eur_mwh": float(da[h_act]),
            "da_recharge_eur_mwh": float(da[h_rech]),
            "activation_revenue_eur": revenue,
            "foregone_da_energy_eur": foregone_da,
            "recharge_cost_eur": recharge,
            "aging_cost_eur": aging,
            "net_cost_eur": net_cost,
            "net_cost_floor_eur": net_cost_floor,
            "net_cost_rebap_eur": net_cost_rebap,
            "gross_rent_B2_eur": float(rent.loc[day, "B2"]),
            "gross_rent_B3_eur": float(rent.loc[day, "B3"]),
            "impact_B2": net_cost / float(rent.loc[day, "B2"]),
            "impact_B3": net_cost / float(rent.loc[day, "B3"]),
        })

    df = pd.DataFrame(rows)
    df.to_csv(OUT.with_suffix(".csv"), index=False)

    def q(x, a):
        return float(np.quantile(x, a))

    summary = {
        "n_days": int(len(df)),
        "contract_mw": CONTRACT_MW,
        "tau_h": TAU_H,
        "eta": ETA,
        "deg_eur_mwh": DEG_EUR_MWH,
        "net_cost_mean_eur": float(df.net_cost_eur.mean()),
        "net_cost_median_eur": float(df.net_cost_eur.median()),
        "net_cost_p10_eur": q(df.net_cost_eur, 0.10),
        "net_cost_p90_eur": q(df.net_cost_eur, 0.90),
        "net_cost_min_eur": float(df.net_cost_eur.min()),
        "net_cost_max_eur": float(df.net_cost_eur.max()),
        "net_cost_floor_mean_eur": float(df.net_cost_floor_eur.mean()),
        "net_cost_floor_median_eur": float(df.net_cost_floor_eur.median()),
        "net_cost_floor_p10_eur": q(df.net_cost_floor_eur, 0.10),
        "net_cost_floor_p90_eur": q(df.net_cost_floor_eur, 0.90),
        "net_cost_rebap_mean_eur": float(df.net_cost_rebap_eur.mean()),
        "net_cost_rebap_median_eur": float(df.net_cost_rebap_eur.median()),
        "net_cost_rebap_p10_eur": q(df.net_cost_rebap_eur, 0.10),
        "net_cost_rebap_p90_eur": q(df.net_cost_rebap_eur, 0.90),
        "negative_cost_days": int((df.net_cost_eur < 0).sum()),
        "positive_cost_days": int((df.net_cost_eur > 0).sum()),
        "negative_cost_days_rebap": int((df.net_cost_rebap_eur < 0).sum()),
        "positive_cost_days_rebap": int((df.net_cost_rebap_eur > 0).sum()),
        "net_revenue_mean_eur": float(-df.net_cost_eur.mean()),
        "net_revenue_floor_mean_eur": float(-df.net_cost_floor_eur.mean()),
        "net_revenue_rebap_mean_eur": float(-df.net_cost_rebap_eur.mean()),
        "impact_B2_mean": float(df.impact_B2.mean()),
        "impact_B2_median": float(df.impact_B2.median()),
        "impact_B2_p10": q(df.impact_B2, 0.10),
        "impact_B2_p90": q(df.impact_B2, 0.90),
        "impact_B3_mean": float(df.impact_B3.mean()),
        "impact_B3_median": float(df.impact_B3.median()),
        "impact_B3_p10": q(df.impact_B3, 0.10),
        "impact_B3_p90": q(df.impact_B3, 0.90),
        "activation_revenue_mean_eur": float(df.activation_revenue_eur.mean()),
        "foregone_da_mean_eur": float(df.foregone_da_energy_eur.mean()),
        "recharge_cost_mean_eur": float(df.recharge_cost_eur.mean()),
        "aging_cost_mean_eur": float(df.aging_cost_eur.mean()),
    }
    OUT.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"wrote {OUT.with_suffix('.csv')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
