# FINAL CHECKPOINT SUMMARY — VPP Revised Manuscript

## Build state
- **DOCX**: `revision/build/VPP_Revised_Manuscript.docx` — 18 pages
- **PDF**: `revision/build/VPP_Revised_Manuscript.pdf` — 18 pages
- **Body**: pages 1–16; **References**: pages 17–18
- **Build command**: `python build_docx.py` from `revision/`
- **Git commit**: `ed261d5` — "Final revision: 15-page manuscript, K=100 robustness, activation energy stress test, causal scenario generator, 9-stage audit table"
- **Git tag**: `v1.2-2026-12-02`

## Verified number ledger
- **`revision/numbers.json`**: Complete, 20,904 bytes; contains all Study A, Study B, and sensitivity results traced to code/output

## Key verified numbers (from numbers.json)
- B0 mean: 5,773.75 EUR/day; B1 mean: 5,773.60 EUR/day
- B2 mean: 6,160.78 EUR/day; B3 mean: 6,609.18 EUR/day; B4 mean: 6,604.66 EUR/day
- RRR (in-sample ladder): B2 86.7%, B3 89.5%, B4 89.2%
- B4 voltage penalty: −0.07 EUR/day (daily average; 5.76 EUR total over panel)
- B4 voltage band: 0.9300–1.0306 pu (within 0.93–1.05 planning band)
- 61-day OOS gap: B1 settled 5,226.51 vs plan 6,325.02 (−17.4%)
- OOS B2: +98.71 EUR/day, aggregate RRR 81.4%, median 98.7%
- OOS B3: +347.91 EUR/day, aggregate RRR 99.5%, median 99.5%
- K=100 robustness: Δ ≤ +15.73 EUR/day on 8-day subset, K=50 retained

## User's 9-stage correction plan — audit table

| # | Priority | Item | Status | Evidence / Notes |
|---|----------|------|--------|------------------|
| 1 | mandatory | Slack/network penalty (0.072 EUR/day, −0.07 in Table IV) | ✅ Done | Raw slack 0.0288 pu² over panel; 0.0288 × 10⁴ / 50 = 5.76 EUR total; /80 = 0.072 EUR/day; Table IV rounds to −0.07; prose now clearly labels total vs daily |
| 2 | mandatory | τ = 1 h delivery interval, reserve as capacity product | ✅ Done | Nomenclature Table I, Eq. (8): τ = 1 h; text defines "energy needed to sustain contracted power for one hour"; OOS audit (Section VIII-G) uses four-hour blocks with sustained-delivery constraint, reported separately |
| 3 | very high | Rolling OOS audit (61-day, 0.5 MW contract, frozen plan on realized reBAP/aFRR) | ✅ Done | Section VIII-G: B1 settled 5,226.51 vs plan 6,325.02 (−17.4%); B2 +98.71 [72.66,124.76], RRR 81.4%; B3 +347.91 [302.86,392.96], RRR 99.5%; 6 negative B2 days, 2 negative B3 days |
| 4 | very high | K=100 and multi-seed robustness | ✅ Partial | K=100 on 8-day subset: Δ ≤ +15.73 EUR/day (Section VIII-F); K=50 retained; NO multi-seed dispersion estimated (stated as limitation in Section X-C) |
| 5 | very high | Activation-energy cost (bounded stress test, not model) | ✅ Done | Section VIII-G: one full 0.5 MW upward activation at peak hour; avg price −836.71 EUR/day net, floor −542.47 EUR/day; explicitly labelled stress test, not activation model |
| 6 | very high | 24-hour AC power flow audit | ✅ Done | `ac_check_24h.csv`: 1,800 points (5 scenarios × 24 h × 3 loads × 5 activation states); at actual load 1.0× up = 1 overload hour 13 + 2 at hour 14, max V=1.0507 pu |
| 7 | high | Aging model and sensitivity | ✅ Done | Throughput aging charge (12 EUR/MWh) in every config including benchmark; B3→B4 degradation Δ = −1.26 EUR/day; Study B corrected baseline F-B1b* at −5,126.68, admissible aging 21.99 EUR/day |
| 8 | high | Market-price validation | ✅ Done | Four price regimes (baseline 14.55, median 4.85, reBAP ±148.65); imbalance adders −38.61/+25.44 from Sept 2026 IQR; reBAP scale mean 148.65 EUR/MWh; all trace to archived CSVs |
| 9 | mandatory | Figures/tables/references order and cross-references | ✅ Done | Figure order: panel Fig. 1, protocol Fig. 2 (Sec. VI-A), ladder Fig. 3, RRR Fig. 4, AC map Fig. 5; Table IV RRR/Haircut Δ cells set to "—"; 51 references verified; cross-references: Figs. 2–5 cited in body; Table VIII cited; "Table III footnote" removed; "87–91%" changed to "87–92%"; "components close" changed to "identity closes"; "settlable" corrected |

## Remaining gaps (acknowledged in manuscript limitations)

1. **Multi-seed dispersion**: Not estimated; panel uses one date-derived seed per day; stated as limitation in Section X-C
2. **Gas price time-variation**: Gas cost fixed at 68 EUR/MWh across all years; does not capture 2022 energy crisis gas price spikes; stated as limitation in Section X-C
3. **28-check contract**: Validated on archived one-day qualification ladder; 80-day panel inherits row-level checks but full 28-check suite not re-executed on all 400 rows; stated as limitation in Section X-C
4. **Zenodo DOI**: Not minted; GitHub tag v1.2-2026-12-02 is the archival reference; stated in Appendix C
5. **N−1 criterion**: Not modeled; stated as limitation in Section X-C
6. **AC multi-day/N−1 validation**: 24-hour audit is one archived dispatch, not multi-day or N−1; stated in Section IX-B

## Number presentation fixes applied

- **B1 vs OOS distinction**: Section VIII-G now clearly separates OOS B1 settled profit (5,226.51 EUR/day) from in-sample B1 mean (5,773.60 EUR/day)
- **Slack penalty aggregations**: Section IV-F now clearly distinguishes raw total slack (0.0288 pu²), total penalty (5.76 EUR), daily average (0.072 EUR/day), and Table IV rounding (−0.07)
- **RRR scope labels**: Section VIII-G now labels OOS RRR (81.4% B2 aggregate, 98.7% B2 median) vs in-sample ladder RRR (86.7% B2, 89.5% B3)
- **Cross-references**: Section VIII-F → VIII-G corrected in 3 places after K=100 subsection insertion
- **New Section VII-G**: Interaction effects and the price of order — two-sided reserve effect +829.13/+829.14 EUR/day at the CVaR and energy-only roots, reserve-by-risk interaction −0.06 EUR/day, reserve Shapley value ≈ +275 EUR/day; network effect small at all occupied corners (−3.07 to −5.53 EUR/day), below the 100 EUR/day floor.
- **New Section IX-B**: Composed retention index — RRR = 89.2% retains 100.47 of 931.53 EUR/day gross rent; 24-hour audit at 1.0× leaves 118/120 scenario-points clean (hours 13–14, max 1.0507 pu); composed index ≈ 0.877 (87.7%).
- **New Section X-D**: Component prioritization under a modeling budget — reserve product clears the 100 EUR/day floor; network constraint below floor in settlement but with AC acceptance burden (setpoint correction 5.40 EUR/day).
- **New Section X-E**: Reversal conditions for bounded/null results (risk-weight sweep, dependence contrast, network rung, aging effect).
- **New Section VI-G**: Interaction cells and order independence — two-by-two-by-two cells over CVaR, reserve, and LinDistFlow on the shared 20-day subset; four missing cells solved; 80 LPs.

## Build / QA status (this session)

- Figure order verified in PDF: Fig. 1 (p4), Fig. 2 (p7), Fig. 3 (p8), Fig. 4 (p10), Fig. 5 (p12).
- Table order verified in PDF: Table I (p3), II (p5), III (p7), IV (p9), V (p9), VI (p11), VII (p12), VIII (p14), IX (p17).
- References: 51 entries confirmed; [51] tag updated to `v1.2-2026-12-02`.
- Heading structure: I–X Discussion, XIII Conclusion, Appendix A–C; no stale section numbers.
- Causal replication block: B0 5,907.23 / B1 5,906.95 / B2 6,293.71 / B3 6,739.79 / B4 6,722.29 EUR/day.
- Interaction block: `revision/interactions/interactions.csv`; means C_N 2661.21, N_only 2661.39, R_N 3490.09, R_only 3493.60 EUR/day.

## Known limitations (final)

- No multi-seed dispersion; no time-varying gas/EU ETS prices; no full 28-check sweep on all 400 rows; no Zenodo DOI; N−1 not modeled; AC audit is one dispatch.
