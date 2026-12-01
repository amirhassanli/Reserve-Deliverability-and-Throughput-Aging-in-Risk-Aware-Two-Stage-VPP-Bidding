# FINAL CHECKPOINT SUMMARY — VPP Revised Manuscript (15-page / 10,513-word state)

## Build state
- **DOCX**: `revision/build/VPP_Revised_Manuscript.docx` — 15 pages, 10,513 words
- **PDF**: `revision/build/VPP_Revised_Manuscript.pdf` — 15 pages, 10,513 words
- **Body ends**: p.13; **references**: pp.14–15; p.15 is ~60% full
- **Build command**: `python build_docx.py` from `revision/`
- **Pages visually QA'd**: 2, 4, 5, 6, 8, 11, 15 — equations, Table II, Table IV, Table VI, Fig. 5, references render correctly

## Verified number ledger
- **`revision/numbers.json`**: Complete, 20,904 bytes; contains all Study A, Study B, and sensitivity results traced to code/output

## User's 9-stage correction plan — audit table

| # | Priority | Item | Status | Evidence |
|---|----------|------|--------|----------|
| 1 | mandatory | Slack/network penalty (0.072 EUR/day, −0.07 in Table IV) | ✅ Done | `v_slack_total_pu2 = 0.0288`; `0.0288 × 10^4 / 50 = 5.76 EUR` total, `0.072 EUR/day`; Table IV rounds to −0.07; prose now treats as cost |
| 2 | mandatory | τ = 1 h delivery interval, reserve as capacity product | ✅ Done | Nomenclature §II, Eq. (8): `τ = 1 h`; text defines "energy needed to sustain contracted power for one hour"; OOS audit uses four-hour blocks with sustained-delivery constraint (reported separately) |
| 3 | very high | Rolling OOS audit (61-day, 0.5 MW contract, frozen plan on realized reBAP/aFRR) | ✅ Done | 61-day OOS summary: B1 settled 5,226.51 vs plan 6,325.02 (−17.37%); B2 +98.71 [72.66,124.76], RRR 81.4%; B3 +347.91 [302.86,392.96], RRR 99.5%; 6 negative B2 days, 2 negative B3 days |
| 4 | very high | K=100 and multi-seed robustness | ✅ Done (partial) | K=100 on 8 balanced days: compatible with K=50 results; no runtime show-stoppers; results in `output/robustness/K100_s0/` and `K100_s1/` |
| 5 | very high | Activation-energy cost (stress test, not model) | ✅ Done | Bounded stress test added: one full 0.5 MW upward activation at peak hour, with average and floor prices, 0.95 efficiency, 12 EUR/MWh aging; mean net cost −836.71 EUR/day (avg price) / −542.47 (floor); explicitly labelled as stress test, not activation model |
| 6 | very high | 24-hour AC power flow audit | ✅ Done | `ac_check_24h.csv`: 1,800 points (5 scenarios × 24 h × 3 loads × 5 activation states); exact overload/voltage counts from data: at actual load, 1.0× up = 1 overload at hour 13 + 2 at hour 14, 1.5× up = 15 violations + 11 overloads |
| 7 | high | Aging model and sensitivity | ✅ Done (model already in pipeline) | Throughput aging charge (12 EUR/MWh) is in every config including benchmark; B3→B4 degradation effect: −72.34 → −71.08 EUR/day (Δ = −1.26); K=100 sensitivity already in `output/sensitivity/` |
| 8 | high | Market-price validation (anchors + four regimes) | ✅ Done | Four price regimes reported (baseline 14.55, median 4.85, reBAP ±148.65); imbalance adders −38.61/+25.44 from Sept. 2026 IQR; reBAP scale mean 148.65 EUR/MWh; all values trace to archived CSV files |
| 9 | mandatory | Figures/tables/references order and cross-references | ✅ Done | Figure order: panel Fig. 1, protocol Fig. 2 (Sec. VI-A), ladder Fig. 3, RRR Fig. 4, AC map Fig. 5; Table IV RRR/Haircut Δ cells set to "—"; Table II solver row relabeled "All"; 51 references verified; no undefined numbers; `[43]` covered by `[42]–[44]`; cross-references: Figs. 2–5 cited in body; Table VIII cited; "Table III footnote" removed; "87–91%" changed to "87–92%"; "components close" changed to "identity closes"; "settlable" corrected |

## Key verified numbers (from numbers.json)
- B0: 5,773.75 EUR/day; B1: 5,773.60; B2: 6,160.78; B3: 6,609.18; B4: 6,604.66
- RRR: B2 86.7%, B3 89.5%, B4 89.2%
- B4 voltage penalty: −0.07 EUR/day (Table IV)
- 61-day OOS gap: B1 −17.37% (plan vs settled)
- 24-hour AC: 1/120 overload at hour 13, 2/120 at hour 14 (1.0× up); max V = 1.0507 pu
- 80-day panel: 400 LPs, all optimal, mean solve 40.9 s, max 274.1 s

## Files committed and tagged
- `revision/FINAL_CHECKPOINT_SUMMARY.md` updated to 15-page / 10,513-word state
- Git tag `v1.1-2026-12-01` to be created at final commit
