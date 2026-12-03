# FINAL CHECKPOINT SUMMARY — VPP Revised Manuscript

## Build state

- **DOCX**: `revision/build/VPP_Revised_Manuscript.docx`
- **PDF**: `revision/build/VPP_Revised_Manuscript.pdf`
- **Pages**: 17 (body pp. 1–15; references begin p. 16 and finish p. 17)
- **Words**: 12,212 (DOCX build report)
- **Tables / figures**: 10 / 5
- **References**: 51 entries, [1]–[51], all cited in the body
- **Build command**: `.venv/Scripts/python.exe revision/build_docx.py` (from the repository root)
- **Code tag**: `v1.3-2026-12-03` (reference [51]; create tag after committing)

## Reviewer must-fix closure

- **A1 — retention arithmetic**: corrected to RRR = 89.2%, gross rent 931.53 EUR/day, retained 831.06, haircut 100.47. The identity is 100.47 = 133.56 + 11.15 − 44.31 + 0.07 (unrounded components; displayed values can differ by 0.01).
- **A2/A3 — number and checkpoint consistency**: stale `+275` Shapley and `retains 100.47` claims removed from manuscript and checkpoint; old 18-page statement replaced by the final 17-page build.
- **A4 — abstract**: 249 words, 14 numeric tokens; no undefined acronyms or unstated claims.
- **A5 — activation energy**: reported under both conventions rather than one: aFRR activation-energy price gives +836.71 EUR/day net revenue (61/61 positive); reBAP gives −15.29 EUR/day net revenue (42 positive-cost, 19 negative-cost days). No systematic under/overstatement is claimed.

## Verified headline numbers

- **Ladder (80 days, EUR/day)**: B0 5,773.75; B1 5,773.60; B2 6,160.78; B3 6,609.18; B4 6,604.66.
- **RRR (in-sample)**: B2 86.7%; B3 89.5%; B4 89.2%.
- **Reserve steps**: B0→B1 −0.14 [−0.16, −0.12]; B1→B2 +387.17 [374.43, 399.92]; B2→B3 +448.40 [435.61, 461.18]; B3→B4 −4.51 [−6.98, −2.04].
- **B4 voltage penalty**: −0.07 EUR/day; raw slack 0.0288 pu² over the panel, 5.76 EUR total; band 0.9300–1.0306 pu; zero hard violations.
- **Causal 80-day replication (EUR/day)**: B0 5,907.23; B1 5,906.95; B2 6,293.71; B3 6,739.79; B4 6,722.29; B3→B4 −17.49 (below floor); B0→B1 −0.28.
- **Factorial (20 days)**: Shapley C −0.86, R +828.24, N −3.96 EUR/day; C×R +0.003 [−0.008, +0.014] with 12/20 sign flips; C×N −2.46 [−5.40, +0.48]; network effect −3.07 without C/R and −5.53 with both.
- **K = 100 (8 days)**: B4 mean −6.71 EUR/day; B4 RRR +0.20 pp; B3 +0.03 pp; B2 −0.01 pp. Daily B4 differences +15.76, +3.67, +27.21, −36.82, +36.36, −105.34, +27.74, −22.28; one day crosses the 100 EUR/day floor. K = 50 retained.
- **Seed dispersion (20 seeds × 8 days, B4)**: mean 9,146.40 EUR/day; seed means 9,093.63–9,177.94; between-seed SD 23.25 (95% CI for the mean 9,135.52–9,157.28); within-day SD 56.97; between-day SD 7,416.53; RRR 88.6% (range 82.5–92.1%, SD 2.7 pp).
- **Fuel sensitivity (20 days, B1/B4)**: B4 profit +904.48 at 30 EUR/MWh and −610.34 at 150 EUR/MWh versus 68; B4−B1 rent changes only +1.78/+1.05; gross rent 927.88/927.60/928.05; RRR 89.2/89.0/89.1%.
- **OOS audit (61 days, 0.5 MW)**: B1 settled 5,226.51 vs plan 6,325.02 (−17.4%); B2 +98.71 [72.66, 124.76], aggregate RRR 81.4%, median 98.7%; B3 +347.91 [302.86, 392.96], aggregate RRR 99.5%, median 99.5%; 6 negative B2 days and 2 negative B3 days.
- **Composed retention**: 0.892 × 0.983 = 0.877; 118/120 scenario-hours free of both voltage violation and overload, with failures concentrated at unique hours 13–14.
- **24-hour AC audit**: 1,800 points; 119/120 voltage-clean at 1.0× upward activation, max 1.0507 pu; 1.5× not deliverable (15/120 voltage violations, 11 overloads).
- **Study B aging**: raw 90.10 → admissible 21.99 EUR/day after the corrected baseline F-B1b* (−5,126.68); 68.11 (76%) was inadmissible throughput.
- **28-check contract**: 25/28 pass on the 400-row export; T21 fails on missing run-level provenance; two checks are not evaluable. The one-day ladder passes 26/28 at probe level; no 28/28 claim is made.

## User's 9-stage correction plan — final status

| # | Priority | Item | Status | Evidence |
|---|---|---|---|---|
| 1 | mandatory | Slack/network penalty | Done | Raw slack 0.0288 pu²; 5.76 EUR total; 0.072 EUR/day; Table IV −0.07; no hard violations |
| 2 | mandatory | τ / reserve delivery | Done | τ = 1 h in notation and Eq. (8); hourly capacity product; OOS four-hour block reported separately |
| 3 | very high | Rolling OOS | Done | Section VIII-G; 61 days, 0.5 MW, frozen plan, realized reBAP/aFRR; B1 gap −17.4%, B2/B3 RRR 81.4%/99.5% |
| 4 | very high | K increase / multi-seed | Done | Section VIII-F K = 100; Section VIII-H 20-seed dispersion; K = 50 retained |
| 5 | very high | Activation-energy cost | Done | Section VIII-G; both aFRR activation-energy and reBAP conventions; bounded stress test, not optimized |
| 6 | very high | 24-hour AC power flow | Done | Section IX-B; 1,800 points; 119/120 voltage-clean at 1.0×; 1.5× not deliverable |
| 7 | high | Aging model / sensitivity | Done | Section IX-C; raw 90.10 → 21.99 EUR/day; corrected baseline F-B1b* |
| 8 | high | Market-price validation | Done | Renamed "sensitivity to price anchors"; four regimes; RRR 88.6–89.1%; fuel 30/68/150 EUR/MWh |
| 9 | mandatory | Figures / tables / references | Done | 5 figures in order; 10 tables in order; 51 references all cited; cross-references checked |

## Build / QA status

- **Figure order in PDF**: Fig. 1 p. 4; Fig. 2 p. 6; Fig. 3 p. 8; Fig. 4 p. 9; Fig. 5 p. 13.
- **Table order in PDF**: I p. 3; II p. 4; III p. 7; IV p. 8; V p. 8; VI p. 10; VII p. 11; VIII p. 12; IX p. 13; X p. 15.
- **Section structure**: I–XI, with Conclusion correctly numbered XI (no stale XIII).
- **References**: 51 entries in two 8-pt columns; [40], [41], [46], [48] anchored in the body; [51] tag `v1.3-2026-12-03`.
- **Panel audit**: 400/400 optimal; mean solve 40.9 s; max 274.1 s; maximum balance residual 4.3 × 10^−15 MWh.
- **Page gate**: 17 pages, inside the 15–17-page requirement.

## Remaining limitations (acknowledged in the manuscript)

1. AC audit is one archived dispatch and one day; no multi-day or N−1 AC study.
2. Gas price is bounded at 30/68/150 EUR/MWh; no time-varying TTF or EU ETS reconstruction.
3. Full 28-check sweep is not passed on all 400 rows (25/28; T21 provenance missing).
4. No Zenodo DOI; GitHub tag `v1.3-2026-12-03` is the archival reference.
5. Activation frequency and duration are not modeled; activation energy is a bounded stress test.
6. No external solver or DRL benchmark; solve time is a feasibility check, not a solver comparison.
7. OOS audit uses a 0.5 MW contract and a price-blind re-dispatch, not a second 1.5 MW sample.
8. Study B is a seven-day, 1.2 MW feeder study with K = 12; not pooled with Study A.
