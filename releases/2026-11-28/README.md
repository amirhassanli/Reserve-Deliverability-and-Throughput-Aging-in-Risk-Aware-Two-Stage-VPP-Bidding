# Release 2026-11-28 — Reserve Rent, Forecast Coverage, and Feeder Voltage

**Package name:** `VPP_Reserve-Rent_Forecast-Coverage_Feeder-Voltage_2026-11-28`
**Release date:** 28 November 2026
**Repository:** https://github.com/amirhassanli/Reserve-Deliverability-and-Throughput-Aging-in-Risk-Aware-Two-Stage-VPP-Bidding

## Manuscript

**Reserve Rent, Forecast Coverage, and Feeder Voltage: A Controlled Ablation of
Virtual Power Plant Scheduling**

Amir Hassanli, Ali Reza Abbasi

| File | Description |
|---|---|
| `Reserve_Rent_Forecast_Coverage_Feeder_Voltage_IEEE.docx` | Final IEEE single-column Word manuscript (281 paragraphs, 9 tables, 6 figures, 66 OMML equations) |
| `Reserve_Rent_Forecast_Coverage_Feeder_Voltage_IEEE.tex` | IEEEtran LaTeX source (9 tables, 6 figures, 36 references) |
| `MANUSCRIPT_FINAL.md` | Markdown source of record |
| `VPP_Reserve-Rent_Forecast-Coverage_Feeder-Voltage_2026-11-28.zip` | Complete reproducibility package (code, data, outputs, figures, docs; 36.8 MB) |

## Key results

- **B ladder (equal-weight mean):** B0 5,773.7 → B4 6,604.7 EUR/day (+830.9, +14.4%).
- Upward reserve +387.2 EUR/day; downward reserve +448.4; CVaR −0.14; LinDistFlow feeder −4.51.
- **T ladder:** T0 5,909.3; T1 6,378.5; T2 6,616.1; T3 6,582.9 EUR/day.
- **Coverage:** T0 0.713 → T1–T3 0.978; 6/80 days below 0.90, minimum 0.50.
- **Voltage:** 0.9300–1.0306 pu; activation-robust slack on 5/80 days; no hard violations.

## What is in the ZIP

```
manuscript/        Word, LaTeX, Markdown, six 300-dpi figures
code/              Unified Pyomo model, B/T ladder runners, sensitivity, statistics, figures
data/processed/    Analysis-ready 2021–2025 hourly panel (parquet)
data/raw/          Raw aFRR/reBAP, capacity-market and Energy-Charts extracts
outputs/unified/   multiday80.csv, final_stats.json, tables, voltage profiles
outputs/trustbid/  trustbid.csv, trustbid_stats.json, per-day JSON
outputs/sensitivity/  sensitivity.csv and per-run JSON
outputs/phase20/   Phase-20 replication
outputs/figures/   Figure artefacts
docs/              Audit, errata, decisions, framework notes
```

## Integrity

```bash
sha256sum VPP_Reserve-Rent_Forecast-Coverage_Feeder-Voltage_2026-11-28.zip
```

The archive was built from the working tree on 2026-11-28 after the final
manuscript rebuild. `README.md` inside the ZIP lists the full manifest,
reproduction commands, and the SHA-256 of the Word and LaTeX files.
