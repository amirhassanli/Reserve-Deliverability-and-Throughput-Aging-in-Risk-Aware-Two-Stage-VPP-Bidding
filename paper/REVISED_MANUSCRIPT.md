# Deliverable Reserve Rent in Virtual Power Plants: Dependence-Aware Risk, Battery Aging, and Feeder Voltage

**Amir Hassanli** and **Ali Reza Abbasi**

A. Hassanli is with Shiraz Municipality, Shiraz, Iran (e-mail: a.hassanli@shiraz.ir). A. R. Abbasi is with the Department of Electrical Engineering, Faculty of Engineering, Fasa University, Fasa, Iran (e-mail: abbasi.a@fasau.ac.ir).

---

## Abstract

A virtual power plant that wins reserve capacity is paid for availability, but the rent is worth what survives opportunity cost, imbalance, aging, and deliverability. With a limited modeling budget, which components justify their complexity? We answer with a controlled ablation on 80 real German day profiles and a separate seven-day feeder test. The reserve realization ratio (RRR)—net profit gain over an energy-only benchmark divided by gross reserve revenue—is the common currency. Upward reserve realizes 86.7% of gross rent and two-sided reserve 89.2%; the two-sided ratio stays within 87–92% in-sample while yearly profit varies widely. A no-look-ahead re-run reproduces the ranking, and the dependence contrast is a bounded null of ±19 EUR/day. The CVaR step is a precisely estimated zero; raising the risk weight buys tail protection at a mean cost below the materiality floor. A LinDistFlow constraint is economically negligible in settlement but is only a screening step; a Newton–Raphson audit is the acceptance test, and 118 of 120 audited scenario-points pass it. In the feeder test, the corrected aging effect is 21.99 EUR/day against a much larger raw estimate. A 61-day out-of-sample settlement on a 0.5 MW contract gives aggregate RRR of 81.4% for B2 and 99.5% for B3, with a 17.4% planning-to-settlement gap for B1. Prices are shaped proxies, not settlements. The contribution is an empirical prioritization and transferable protocol, not a new algorithm: reserve is first-order, the network constraint is second-order in settlement but binding in deliverability, and risk aversion and dependence are bounded nulls.

**Index Terms**—Battery degradation, conditional value-at-risk (CVaR), deliverable reserve, LinDistFlow, reserve realization ratio, virtual power plant (VPP), voltage feasibility.

---

## I. Introduction

A VPP aggregates photovoltaic (PV) and wind generation, battery storage, flexible demand, and small dispatchable units into a market-facing portfolio [1]–[3]. In a day-ahead market the position is submitted before renewable output, load, and prices are realized; battery dispatch, curtailment, and gas generation are recourse decisions.

Reserve capacity is a rent for holding power and stored energy available, not a payment for energy delivered. It is exposed to four haircuts: reserving battery headroom withdraws capacity from energy arbitrage; the reserve position changes imbalance exposure; cycling added or avoided changes aging cost; and the capacity must be physically deliverable at the feeder. Gross reserve revenue answers none of these questions; net profit cannot say how much rent survived.

This paper separates the two. The reserve realization ratio (RRR) is the net profit gain of a reserve rung over its energy-only predecessor, divided by the gross reserve revenue of that rung; one minus RRR is the settlement haircut. A second, physical layer is the activation headroom: the largest fraction of the contracted reserve that remains AC-admissible. The two layers answer different questions and are reported separately, not multiplied into a daily euro amount; the composed question is addressed through an explicit retention index.

The organizing question is a budgeting one: with a fixed scenario and solver budget, which candidate components materially change the first-stage bid and the share of reserve rent that survives? We rank four candidates: risk aversion (CVaR), the reserve product (one- versus two-sided), degradation pricing, and the network constraint. The answer is a prioritization, not a universal ranking: the reserve product is first-order, the network constraint is small in settlement but binding in deliverability, and CVaR and dependence are bounded nulls at the tested settings.

The measurement is a controlled ablation: adjacent configurations differ in exactly one component, the added component is recorded with its predecessor, and every difference is reported against the root and the parent, with a materiality floor fixed before the runs. The market ladder compares an expectation-only benchmark (B0), CVaR bidding (B1), upward reserve (B2), two-sided reserve (B3), and a network-constrained formulation (B4) on German SMARD DE-LU data. A second test applies the protocol to a seven-day feeder ablation on the IEEE 33-bus system [9]. The studies use different plants, windows, and objectives and are not pooled; Study B is an admissibility and LinDistFlow–AC test, not a second market sample. The 80-day panel is a controlled ablation, not a forecast backtest; Sections VII-F and VIII-G add the persistence-centre re-run and the settlement audit.

The paper makes three contributions. First, **a rent metric**: RRR separates gross reserve revenue from realized profit and is stable across seasons, years, and price quantiles even when the profit level is not. Second, **an empirical prioritization**: paired, floor-tested comparisons rank the components and are re-checked under a causal scenario centre. Third, **a reusable protocol**: one component per rung, a pre-registered gate, a settlement identity, and a two-stage LinDistFlow-AC acceptance test. None of the components is new; Section II documents the precedent and the gap.

---

## II. Related Work and Research Gap

### A. Joint Energy–Reserve Bidding: From Gross Revenue to Incremental Reserve Rent

Joint participation in energy and reserve markets is an established VPP scheduling problem. Prior studies develop risk-aware, robust, and stochastic bidding strategies for portfolios with renewable generation, storage, demand response, and other flexible resources [11]–[19]. 

Gross capacity revenue does not identify how much remains after the offer withholds battery headroom from energy arbitrage, changes imbalance exposure, and alters battery throughput. Net profit captures the combined effect but does not distinguish capacity rent from the opportunity cost of the associated dispatch changes.

The unresolved question is not whether a VPP can co-optimize energy and reserve, but how much incremental profit each reserve rung earns after its opportunity cost, under a fixed settlement and scenario design. RRR is an accounting measure for the tested portfolio and settlement regime, not a universal reserve value.

### B. Risk Measures and Scenario Dependence: From Modeling Choice to Decision Value

CVaR is a coherent risk measure [46] and, with related formulations, represents downside exposure in electricity-market decisions [4], [18], [19]. Robust and distributionally robust approaches address a different concern: the decision-maker may not trust a single distribution or scenario set [10], [12], [13], [45]. Scenario generation also encodes structure inherited from forecasts [38]. These methods represent risk, but their presence does not quantify how much a dependence assumption changes the bid.

The unresolved question is the decision value of dependence: how do outcomes change when the same marginal uncertainty is modeled jointly rather than independently, with the remaining model, scenarios, and evaluation days fixed? The paired experiment is a stress test of the stated generator, including its cross-correlations and shared daily random-walk factor. It is not an estimate of empirical dependence, and its findings are limited to the tested portfolio, 20-day subset, and scenario design. The CVaR-weight sweep quantifies the observed mean–tail trade-off at the evaluated weights; it does not establish a universal threshold.

### C. Battery Aging: Separating the Cost Model from Baseline Admissibility

Battery degradation has been incorporated into market scheduling through cycle-life, throughput, and performance-based cost representations [5], [6], building on calendar and cycle aging studies of LiFePO4 cells [40], [41]. VPP studies examine degradation-aware scheduling and co-optimization with the distribution grid [20]–[23]. Battery use has an economic consequence, and its representation can affect dispatch.

A comparison of degradation costs is interpretable only if the dispatches are admissible under the same operating rules. In a relaxed storage model, simultaneous charging and discharging can create artificial throughput. An aging charge then combines the intended degradation cost with the removal or repricing of inadmissible operation, so the difference cannot be attributed to the aging term alone.

The unresolved question is how much of a reported aging effect remains after the baseline's charge–discharge behavior is corrected. Study B compares the raw baseline with a lexicographically corrected baseline, then measures the aging-priced case against the corrected one. In this seven-day feeder study, the raw 90.10 EUR/day difference falls to an admissible 21.99 EUR/day. These figures are specific to the tested plant, window, and proxy, not a general aging-cost estimate.

### D. Distribution-Network Feasibility: Linear Screening and AC Acceptance

VPP scheduling and distribution-network operation have been studied together under voltage or network-security constraints [7], [8], [23]–[25]. LinDistFlow and related radial approximations provide tractable ways to include voltage effects in optimization [9], [26], while the broader power-flow literature documents the assumptions and limits of linearized and relaxed formulations [39], [49].

A linearized-feasible schedule need not satisfy the full AC equations or the operating band. Conversely, a small settlement cost for a network constraint does not establish that a contracted reserve quantity can be activated without voltage or branch-limit violations: one is a screening result, the other physical feasibility.

The unresolved question is the gap between linearized screening and independent AC acceptance, both physically and economically. This paper reports LinDistFlow and the Newton–Raphson audit as two layers. In Study B, the P–Q correction eliminates the reported linearized violations at 4.31 EUR/day, but the AC check gives 0.9261–0.9277 pu, below the 0.93 pu planning floor. A modified setpoint costs 5.40 EUR/day and gives 0.9338–0.9344 pu: it clears the planning floor but remains below the 0.95 pu operating band. The result is not evidence of compliance with that band. The disagreement is itself a result.

### E. Synthesis: What the Controlled Comparisons Add

The cited literature establishes the methods for risk-aware energy–reserve offers, battery aging, and distribution-network constraints. The contribution is narrower: a common attribution discipline applied to selected comparisons, with the two studies kept separate because they use different plants, windows, and objectives.

The paper does not claim that the components are new or that the magnitudes transfer unchanged to other VPPs. It asks which effects are material under the stated designs, which remain below the 100 EUR/day floor, and where physical validation changes the interpretation of a linearized result. Table I summarizes the attribution limits. The paper is not a DRL benchmark: a learned policy asks what action to take, while this ladder asks which component earns its place. It also does not implement an external solver benchmark: every rung uses the same HiGHS/Pyomo stack, so solve time is a feasibility check, not a solver comparison.

**TABLE I**
Representative literature and the attribution questions addressed here

| Literature stream | What the studies establish | Effect not isolated by that design | Controlled comparison here |
|---|---|---|---|
| Risk-aware and joint energy–reserve bidding [11]–[19] | Offers and dispatch can be optimized across energy and reserve under uncertainty and risk preferences. | Incremental contribution of each reserve direction, separated into gross capacity revenue and the associated change in net profit under a common paired design. | B1→B2 and B2→B3 steps; gross reserve revenue, net profit increment, and RRR reported separately. |
| Robust and distributionally robust bidding [10], [12], [13], [45]; scenario generation [38] | Decisions can be protected against uncertainty or distributional ambiguity; scenario structure reflects modeling assumptions. | Decision value of the specified dependence structure versus independent marginals with other inputs fixed. | Paired joint-versus-independent experiment on the stated 20-day subset. |
| Battery aging and degradation-aware scheduling [5], [6], [20]–[23] | Aging costs can be represented in storage scheduling and can affect dispatch. | Portion of a measured aging effect attributable to the aging term rather than inadmissible simultaneous charging and discharging in the baseline. | Raw and corrected Study B baselines compared with the aging-priced case. |
| VPP-distribution coordination and voltage-constrained operation [7], [8], [23]-[26] | Network and voltage constraints can be incorporated into scheduling using linearized or related models. | Quantitative difference between linearized screening and AC acceptance, including the cost of a setpoint that clears the stated planning threshold. | LinDistFlow screening paired with an independent Newton-Raphson audit and reported setpoint cost. |

The table describes what each stream establishes and what its design does not isolate; "not isolated" means the cited studies do not report the decomposition, not that the capability is absent.

---

## III. Plants, Data, and Market Setting

### A. Market-Bidding Plant (Study A)

Study A is a price-taking 5 MW-class portfolio: 4 MW PV, 2 MW wind, a 2.5 MW/5 MWh battery (0.95 efficiencies, 10–90% SoC), and a 1.8 MW gas unit at 68 EUR/MWh. Risk weight β = 0.05, CVaR confidence α = 0.90, K = 50 scenarios, so the tail holds five draws. Reserve is battery-provided; gas is energy-only, which removes the gas–reserve conflict and makes the rent a battery-headroom rent. The two-sided offer is capped at 1.5 MW per direction.

The portfolio is a net generator: D = 0 in Study A, and the 4.2 MW feeder load is exogenous and enters only the LinDistFlow balance. The VPP earns energy and reserve revenue and pays gas, aging, and imbalance; it does not serve the feeder load.

### B. Feeder Plant (Study B)

Study B uses the radial IEEE 33-bus feeder [9] at 12.66 kV, 10 MVA base, with a peak load of 3.715 MW + j2.300 MVAr. Three batteries at buses 6, 18, and 33 (0.30/0.60, 0.40/0.80, and 0.50/1.00 MW/MWh; 1.20 MW/2.40 MWh aggregate) and 0.60 MW PV at buses 7, 24, and 31. Efficiencies are 0.95/0.95, SoC is 10–90% with a cyclic 50% boundary, and inverter headroom is |P| + |Q| ≤ 1.25 P_rated. The plant is smaller and structurally different from Study A; feeder models carry an F-prefix. Study B costs are negative because the objective is the net cost of serving a fixed load, not trading profit.

### C. Data and the 80-Day Panel

The market study uses German DE-LU day-ahead prices and national PV, wind, and load series [27], [28] for 2021–2025. The panel has 80 days: 20 per season and 20 per price quantile (0.10, 0.50, 0.75, 0.90), spread across five years, each with 24 hourly values. National series are scaled to the 5 MW-class portfolio by the ratios in Appendix C. All days are real; the errors around them are modeled.

For each day, K = 50 scenarios multiply the day's profile by a correlated error: price 10% × e_p + 2% × w, load 5% × e_l + 2% × w, PV 15% × e_v + 5% × w, and wind 20% × e_w + 5% × w, where (e_p, e_l, e_v, e_w) has unit variance and correlations of −0.30 between PV and price, −0.40 between wind and price, and −0.30 between PV and wind, and w is a shared daily random walk with standard deviation 0.5. The independent variant sets the cross-correlation to the identity and gives each series its own random walk. The generator is a parsimonious forecast-error representation, not an empirical bootstrap, and is fixed across rungs.

![](figures/fig_panel.png)
**Fig. 1.** The 80-day panel. Each cell is one real German day; the panel is balanced across seasons, years, and day-ahead price quantiles. Every day is solved under all five rungs with the same 50 scenarios, so rung differences are paired within day.

### D. Market Anchors and Proxy Prices

Reserve-capacity and imbalance settlements are shaped proxies, not cleared prices. The reserve price is 14.55 EUR/MW/h (mean cleared German aFRR capacity price, 6–19 Aug. 2026; median 4.85). Imbalance adders are −38.61/+25.44 EUR/MWh, the interquartile range of the hourly reBAP–DA spread in the archived Sept. 2026 window (reBAP scale mean 148.65, so baseline adders are conservative). Both anchors recompute exactly from the archived source files.

The three price parameters are treated as a regime, not as truth: (ρ, γ_L, γ_S) = (14.55, −38.61, +25.44) baseline; (4.85, −38.61, +25.44) median rent; (4.85, −148.65, +148.65) median rent, reBAP scale; (14.55, −148.65, +148.65) mean rent, reBAP scale. The last two are stress tests, not forecasts. Section VIII-D repeats the calculation with reBAP-scale adders.

These prices support controlled comparison, not settlement reconstruction: absolute euro levels are not forecasts but the scale on which retention is measured. The out-of-sample audit of Section VIII-G is the only mapping to realized settlement.

---

## IV. Market Formulation

The model is a two-stage stochastic program with recourse [32]: the day-ahead bid and reserve quantities are first-stage decisions, while battery dispatch, curtailment, gas output, and imbalance are second-stage decisions; Table II defines the notation.

**TABLE II**
Nomenclature of the market formulation

| Symbol | Definition |
|---|---|
| t, s | hour; scenario with weight w_s = 1/K |
| τ | reserve delivery interval (h); τ = 1 h |
| π_t | day-ahead price (EUR/MWh) |
| γ^L_t, γ^S_t | long / short imbalance adders (EUR/MWh) |
| λ^L_t, λ^S_t | long / short settlement prices (EUR/MWh) |
| ρ^up_t, ρ^dn_t | reserve capacity prices (EUR/MW/h) |
| x_t; r^up_t, r^dn_t | day-ahead bid; reserved power up / down (MW, first stage) |
| p^c_s,t, p^d_s,t, e_s,t | charge / discharge power, stored energy (recourse) |
| g_s,t, κ_s,t | gas dispatch; renewable curtailment |
| u^+_s,t, u^−_s,t | surplus / deficit imbalance (MWh/h) |
| P^pv_s,t, P^w_s,t, D_s,t | realized PV, wind, and demand (MW) |
| P, E; η_c, η_d | battery power / energy ratings; efficiencies |
| c_deg; c_g, G | aging charge (EUR/MWh); gas cost / capacity |
| β, α; k\* | CVaR weight / confidence level; tail draws |
| v_j,t; \|V\|_j,t | squared voltage variable; reported voltage magnitude (pu) |

### A. Settlement Convention and Energy Balance

A day-ahead quantity x_t is settled at π_t; deviations are penalized in both directions:

$$
\mathrm{settlement}_{s,t} = \pi_t x_t + \lambda^{L}_{t} u^{+}_{s,t} - \lambda^{S}_{t} u^{-}_{s,t},
\quad \lambda^{L}_{t} = \pi_t + \gamma^{L}_{t},
\quad \lambda^{S}_{t} = \pi_t + \gamma^{S}_{t},
\tag{1}
$$

with γ^L_t ≤ 0 ≤ γ^S_t. A surplus u^+ > 0 earns λ^L_t; a deficit u^− > 0 costs λ^S_t. Since λ^L_t ≤ π_t ≤ λ^S_t, deviating is never profitable on its own; this property is used by the settlement identity (Appendix A) and the leak test (Section VI-C). Under a net convention,

$$
u^{+}_{s,t} - u^{-}_{s,t} = y_{s,t} - x_t,
\quad u^{+}_{s,t}, u^{-}_{s,t} \ge 0,
\tag{2}
$$

so no binary variable enters the market block. With realized renewable output and demand,

$$
y_{s,t} = P^{pv}_{s,t}(1-\kappa^{pv}_{s,t}) + P^{w}_{s,t}(1-\kappa^{w}_{s,t}) + g_{s,t} - p^{c}_{s,t} + p^{d}_{s,t} - D_{s,t},
\tag{3}
$$

$$
0 \le p^{c}_{s,t} \le P, \quad 0 \le p^{d}_{s,t} \le P, \quad 0 \le g_{s,t} \le G, \quad 0 \le \kappa_{s,t} \le 1.
\tag{4}
$$

### B. Storage, Reserve, and Deliverability

The battery follows a cyclic daily trajectory:

$$
e_{s,t} = e_{s,t-1} + \left(\eta_c p^{c}_{s,t} - p^{d}_{s,t}/\eta_d\right)\Delta t,
\quad e_{s,0} = e_{s,24} = 0.5E,
\tag{5}
$$

$$
0.1E \le e_{s,t} \le 0.9E.
\tag{6}
$$

Reserved capacity must be deliverable in every scenario because the reserve position is chosen before the scenario is revealed:

$$
p^{d}_{s,t} + r^{up}_{t} \le P, \qquad p^{c}_{s,t} + r^{dn}_{t} \le P,
\tag{7}
$$

$$
e_{s,t} - r^{up}_{t}\tau/\eta_d \ge 0.1E, \qquad e_{s,t} + \eta_c r^{dn}_{t}\tau \le 0.9E.
\tag{8}
$$

Equation (8) couples upward reserve to available discharge headroom and downward reserve to available charge headroom. Both directions are reported separately. The delivery interval is τ = 1 h, so the energy terms in (8) are the energy needed to sustain the contracted power for one hour. The 80-day ladder uses this hourly product; the out-of-sample audit in Section VIII-G uses four-hour capacity blocks with a sustained-delivery constraint, a stricter test, and is reported separately. The gas unit does not provide reserve, so no gas–reserve capacity constraint is imposed.

### C. Objective and Aging Charge

Scenario profit aggregates day-ahead settlement, imbalance settlement, reserve-capacity revenue, gas cost, and throughput aging charge. The B4 rung additionally subtracts the voltage-band penalty \(\Pi^{V}_s\):

$$
\Pi_s = \sum_t \left[\pi_t x_t + \lambda^{L}_{t} u^{+}_{s,t} - \lambda^{S}_{t} u^{-}_{s,t} + \rho^{up}_{t} r^{up}_{t} + \rho^{dn}_{t} r^{dn}_{t} - c_g g_{s,t} - c_{deg}(p^{c}_{s,t}+p^{d}_{s,t})\Delta t\right],
\tag{9}
$$

$$
\max\ (1-\beta)\,\mathbb{E}[\Pi-\Pi^{V}] + \beta\,\mathrm{CVaR}_{\alpha}(\Pi-\Pi^{V}),
\tag{10}
$$

where \(\Pi^{V}_s=10^{4}\sum_t\sum_j(s^{-}_{j,t}+s^{+}_{j,t})\) for B4 and \(\Pi^{V}_s=0\) for B0–B3. At β = 0 this recovers expectation-only bidding. Equation (9) contains no activation term because reserve is a capacity product; activation energy is not optimized but is stress-tested in Section VIII-G.

The aging charge is linear in throughput:

$$
c_{deg} = \frac{C_{batt}}{2 E N_{cyc}}.
\tag{11}
$$

For E = 5 MWh, N_cyc = 6,000, and C_batt = 720 kEUR (144 EUR/kWh), c_deg = 12 EUR/MWh. The charge applies to every configuration, including the benchmark: aging is an asset property, not a model variant.

### D. CVaR by the Rockafellar–Uryasev Representation

$$
\mathrm{CVaR}_{\alpha}(\Pi) = \max_{\eta}\left\{\eta - \frac{1}{K(1-\alpha)}\sum_s \max(0,\eta-\Pi_s)\right\},
\tag{12}
$$

$$
z_s \ge \eta-\Pi_s, \quad z_s \ge 0, \quad \mathrm{CVaR} = \eta - \frac{1}{K(1-\alpha)}\sum_s z_s.
\tag{13}
$$

With K equiprobable scenarios, the empirical tail contains

$$
k^{*} = \mathrm{round}\left(K(1-\alpha)\right)
\tag{14}
$$

draws. At K = 50 and α = 0.90, k\* = 5. The floating-point convention that makes a naive ceiling return six draws is documented in Appendix B; the exported count is checked against (14).

### E. Degeneracy and the Zero-Overlap Check

Because c_deg > 0, λ^L_t < π_t, and λ^S_t > π_t, charging and discharging in the same hour is never profitable, and the LP relaxation admits zero simultaneous charge/discharge. The realized charge–discharge overlap is tested against 10^−6 MWh and is zero on every one of the 400 rows. This is a stronger and simpler statement than a lexicographic second stage, and the feeder study uses this check to reject its uncorrected baseline.

### F. LinDistFlow Block and Voltage Notation

For a radial feeder with branch set L and bus set N, the squared-voltage variable is

$$
v_{j,t} = v_{i,t} - 2\left(r_{ij} P_{ij,t} + x_{ij} Q_{ij,t}\right), \qquad v_{0,t}=1,
\tag{15}
$$

$$
\sum_{k\in ch(j)} P_{jk,t} = P_{ij,t} - p_{j,t}, \qquad \sum_{k\in ch(j)} Q_{jk,t} = Q_{ij,t} - q_{j,t},
\tag{16}
$$

$$
v^{min} - s^{-}_{j,t} \le v_{j,t} \le v^{max} + s^{+}_{j,t}, \qquad s^{-},s^{+}\ge 0,
\tag{17}
$$

where \(v_{j,t}=|V_{j,t}|^2/V_0^2\) is squared voltage in per unit, and r_ij and x_ij are branch resistance and reactance on the 10 MVA base. The planning band is applied to the square: \(v^{min}=0.93^2\) and \(v^{max}=1.05^2\). Reported voltages are magnitudes, \(|V|/V_0=\sqrt{v}\): a reported minimum of 0.9300 pu means v = 0.8649 pu².

The band uses slacks priced at 10^4 EUR/pu². The charged penalty is the scenario mean

$$
\Pi^{V} = \frac{10^{4}}{K}\sum_{s=1}^{K}\sum_{t=1}^{24}\sum_{j\in N}\left(s^{-}_{j,t}+s^{+}_{j,t}\right),
$$

so the raw slack sum is divided by K; without the 1/K factor the penalty would be K times the expected value. On the 80-day panel the raw total slack is 0.0288 pu² over all days, scenarios, hours, and buses. Dividing by K = 50 gives 5.76 EUR over the panel, or 0.072 EUR/day, reported in Table IV as −0.07. The largest daily raw total is 0.0109 pu², or 2.8 × 10^−7 pu² per scenario-hour-bus entry: solver tolerance, not an economic violation. There are no hard violations of the 0.93/1.05 band, and the penalty is a reporting device, not a profit source.

---

## V. Feeder Formulation (Study B)

Study B minimizes the net cost of serving a fixed load. It reuses the LinDistFlow block (15)–(17) and adds a piecewise-linear cycle-depth aging cost:

$$
\mathrm{cost}_{deg} = \sum_k \phi_k \delta_k, \qquad 0 \le \delta_k \le d_k - d_{k-1},
\tag{18}
$$

a cycle-depth proxy, not the full degradation model of [6]. Real-time active–reactive correction is priced rather than free:

$$
\min\ c_q \sum_{t}\sum_j |q_{j,t}| + c_s \sum_{j,t}\left((s^{-}_{j,t})^2+(s^{+}_{j,t})^2\right).
\tag{19}
$$

The absolute-value term is represented by two nonnegative half-spaces, \(q_j = q_j^{+} - q_j^{-}\), \(q_j^{+},q_j^{-}\ge 0\), with both halves penalized. The loss variable ℓ is defined by the LinDistFlow branch-flow relation and omitted from the voltage-drop equation because the linearized model drops the \((r^2+x^2)\ell\) term.

Each operating point is checked by Newton–Raphson [34] on the full AC equations at the same injection vector. The linearized and nonlinear statements are reported separately; where they disagree, the nonlinear result is binding.

---

## VI. Experimental Design and Protocol

### A. The Five-Step Protocol

Fig. 2 shows the five-rung protocol, a reusable procedure rather than a property of these two plants:

1. **Fix the floor and the checks before the run.** The materiality floor is two-sided, 100 EUR/day in absolute value (Section VI-D); a result below it is a null, not a small positive.
2. **Build a one-component ladder.** Each rung adds exactly one modeling component to its predecessor and records it in the manifest; no rung changes two things at once.
3. **Decompose every euro.** Each row satisfies the settlement identity of Appendix A: day-ahead + reserve + imbalance + gas + aging + network penalty = net profit, to 10^−6 EUR.
4. **Pair the comparison.** Every rung is solved on the same day, with the same scenarios, seed, and parameters. Differences are paired by day; intervals, t-statistics, Wilcoxon tests, and effect sizes are reported for every step.
5. **Separate the linearized claim from the AC claim.** LinDistFlow feasibility is stated as a linearized claim; the operating point is checked by Newton–Raphson; the nonlinear result is binding.

![](figures/fig1_VPP_ablation_protocol.png)
**Fig. 2.** The five-rung ablation protocol. Each rung adds exactly one component to its predecessor; differences are paired within day under the same 50-scenario, K = 50, α = 0.90 design.

### B. Configuration Ladder

**TABLE III**
Configuration ladder and pre-registered acceptance criteria

| ID | Added relative to predecessor | Acceptance criterion | Threshold |
|---|---|---|---|
| B0 | Benchmark: settlement (1)–(4), storage (5)–(6), aging (11), gas, curtailment | Settlement identity residual | ≤ 0.01 EUR |
| B1 | CVaR objective (10), (12)–(14) | Hourly energy-balance residual | ≤ 10^−6 MWh |
| B2 | Upward reserve r^up with deliverability (7)–(8) | Simultaneous charge/discharge | ≤ 10^−6 MWh/day |
| B3 | Downward reserve r^dn (two-sided capacity product) | Throughput ceiling | ≤ P × 24 MWh/day |
| B4 | LinDistFlow constraint (15)–(17), soft band, priced slack | Voltage slack presented as feasible | = 0 (hard) |
| All | — | Solver status | optimal, gap ≤ 10^−3 |

The rungs are B0–B4; the earlier rolling-horizon re-solve is not a rung. The feeder ladder is separate: F-B0, F-B1b, F-B1b\*, F-B2, F-P1.

### C. Acceptance Gate and Leak Test

Every published row is checked for the settlement identity, objective and tail-count consistency, reserve deliverability, throughput, overlap, voltage violations, and solver status. The 28-check contract was fixed before the runs. On the 400-row export, 25 of 28 hard checks pass; T21 fails because the export omits run-level provenance, and two are skipped because the tie-break column and the one-day artifact are absent. The executed checks include the penalty-aware identity. The one-day ladder passes 26/28 at probe level; we claim the executed checks, not a 28/28 sweep. The leak test sets π_t = 0 and λ^L_t < 0 < λ^S_t, so both imbalance directions are penalized; a positive residual would indicate revenue without energy. The residual is zero to 10^−6 EUR on every rung.

### D. Statistics

For each adjacent pair, the daily difference \(d_i = \Pi_i^{child} - \Pi_i^{parent}\) is computed on the same day. The paper reports the mean difference, its 95% paired t-interval, the t-statistic, the Wilcoxon signed-rank p-value [35], the standardized effect size \(d_z = \bar d / s_d\), the fraction of positive days, and a 10,000-replicate bootstrap interval [37]. Holm's correction is applied to the four ladder steps, the only family for which the paper reports p-values [36]; the feeder, dependence, risk-weight, price-regime, and out-of-sample families are reported as paired intervals and are not given multiplicity-adjusted p-values. The materiality floor is two-sided: a difference is material only if \(|\Delta|\) exceeds 100 EUR/day and its interval excludes zero; a difference below the floor is a null even when it is statistically distinguishable from zero.

### E. Dependence, Risk-Weight, and Price-Regime Designs

The dependence experiment re-solves B1 and B4 on 20 days (every fourth day of the panel) under joint and independent scenario generation. The paired difference is joint minus independent, so a negative value means independent scenarios raise realized profit. The one-at-a-time design is a screening device [33], not a variance-based global sensitivity analysis [48]: it shows whether a factor changes the decision at this resolution.

The risk-weight experiment re-solves B4 at β = 0.30 and β = 0.50 on the same 20 days, holding K, α, prices, and scenarios fixed. It is a sensitivity, not a ladder rung, because changing β changes the objective rather than adding a component.

The price-regime experiment re-solves B4 on the same 20 days under the four regimes of Section III-D. It reports the change in profit, reserve revenue, imbalance cost, and RRR relative to the same-day baseline; absolute levels are never compared across regimes with different windows.

The AC audit uses an archived network-constrained dispatch of Study A—M4 of the one-day qualification ladder, K = 5—at its peak-load hour. Upward activation varies from 0 to 1.5 times the contract in steps of 0.5 for four DER configurations (none, PV, PV+wind, and all DER with reactive control). Each point solves the full AC equations; it is feasible if every bus stays within 0.95–1.05 pu and no branch is overloaded. Section IX-B adds a 24-hour extension. Headroom \(H\) is the largest tested feasible multiple divided by 1.5, a lower bound rather than an interpolation.

### F. Reproducibility Inputs

The panel is generated by `run_unified_multiday.py` with `config.yaml` and `data_loader.build_scenario_panel`. Each day's seed is the SHA-256 hash of its date, so the scenario set is reproducible without storing 400 × 50 profiles. The 400 LPs are solved with HiGHS [31] through Pyomo [50]. Mean solve time is 40.9 s and the maximum is 274.1 s; all 400 rows report optimal status. The maximum hourly energy-balance residual is 4.3 × 10^−15 MWh. Table X lists the run identifier, input hashes, dates, and file names.

The 80 days are the complete evaluation window for the ladder; there is no held-out split within that panel. The scenarios are centered on each day's realized profile, so the exercise measures within-day error dispersion and dependence, not forecast skill. The rung differences are therefore paired and unaffected by forecast quality, but absolute profit levels are optimistic; the paper bases its claims on differences and ratios. Section VIII-G adds a separate rolling out-of-sample settlement audit on 2026 data, which is not pooled with the panel.

### G. Interaction Cells and Order Independence

The published ladder is a path, and the factorial design asks whether the attribution depends on it. The three components are CVaR at β = 0.05, two-sided reserve at the 1.5 MW contract, and the LinDistFlow network rung; the four cells not in the main ladder are solved on the same 20-day subset, and every contrast is read against the same 100 EUR/day two-sided floor.


---

## VII. Results I: Deliverable Reserve Rent

### A. The Ladder and the CVaR Null

Table IV reports the five rungs, and Fig. 3 shows the paired distributions and step effects. Mean profit is 5,773.75 EUR/day at B0 and 5,773.60 at B1, so the CVaR step is −0.14 EUR/day with a paired interval of [−0.16, −0.12] and d_z = −1.66. The interval excludes zero because the paired design is powerful, but the effect is 0.002% of the mean and two orders of magnitude below the 100 EUR/day floor. It is a precisely estimated null: at β = 0.05, a 5% tail weight is too small to move a mean-profit-maximizing bid. Pairing removes the large between-day variation across the 2022 energy crisis and the low-price 2024. Paired deltas use unrounded daily means; displayed means are rounded. Two steps lie inside the floor, B0→B1 and B3→B4; neither is a positive finding.

**TABLE IV**
Study A ladder on the 80-day panel (EUR/day unless noted)

| Rung | Mean | SD | CVaR (α = 0.90) | Δ vs parent | 95% CI (t) | 95% CI (bootstrap) | p (t) | d_z | Days > 0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 5,773.75 | 5,714.76 | 5,109.45 | — | — | — | — | — | — |
| B1 | 5,773.60 | 5,714.78 | 5,114.96 | −0.14 | [−0.16, −0.12] | [−0.16, −0.13] | < 10^−6 | −1.66 | 0% |
| B2 | 6,160.78 | 5,688.85 | 5,502.19 | +387.17 | [374.43, 399.92] | [374.54, 399.64] | < 10^−6 | 6.76 | 100% |
| B3 | 6,609.18 | 5,660.56 | 5,950.05 | +448.40 | [435.61, 461.18] | [435.91, 460.63] | < 10^−6 | 7.80 | 100% |
| B4 | 6,604.66 | 5,660.51 | 5,943.32 | −4.51 | [−6.98, −2.04] | [−7.24, −2.39] | 4.9 × 10^−4 | −0.41 | 2% |

All levels are for one hourly capacity block per day (τ = 1 h) at the 1.5 MW contract and are not annual revenues. A four-hour block scales the capacity payment and changes the opportunity cost, so these euro levels are not directly comparable to a four-hour product; the OOS audit uses four-hour blocks and is reported separately. Δ is computed from unrounded daily means, while displayed cells are rounded independently.

![](figures/fig_ladder.png)
**Fig. 3.** Left: daily profit distribution by rung on the 80-day panel (box: interquartile range; whiskers: 1.5 × IQR; dots: days outside the whiskers). Right: paired step differences with 95% bootstrap intervals; the dashed line is the 100 EUR/day materiality floor.

### B. Reserve Rent and the Reserve Realization Ratio

Upward reserve adds 387.17 EUR/day and two-sided reserve adds 448.40; both steps are material, positive on every day, and have effect sizes above 6.7. Gross reserve revenue rises from 446.79 to 933.19 EUR/day, a factor of 2.09. The incremental down-reserve revenue is 486.40 and the incremental net gain is 448.40, so the second direction realizes 92.2% of its incremental rent, higher than the 86.7% of the first. Downward reserve uses less contested charge headroom and reduces cycling rather than displacing discharge.

We define the reserve realization ratio for rung r as

$$
\mathrm{RRR}_r = \frac{\bar\Pi_r - \bar\Pi_{B1}}{\bar R_r},
\qquad \text{haircut}_r = 1-\mathrm{RRR}_r,
\tag{20}
$$

where \(\bar R_r\) is the mean gross reserve revenue and B1 is the energy-only benchmark with the same CVaR objective. The ratio is the cents of each euro of capacity rent that remain after opportunity cost, imbalance, gas, aging, and network settlement. Table V reports the components.

**TABLE V**
Settlement decomposition and reserve realization (mean EUR/day)

| Component | B1 | B2 | B3 | B4 | Δ (B1→B4) |
|---|---:|---:|---:|---:|---:|
| Day-ahead revenue | 8,268.95 | 8,190.16 | 8,130.99 | 8,135.40 | −133.56 |
| Reserve revenue | 0.00 | 446.79 | 933.19 | 931.53 | +931.53 |
| Imbalance cost | −128.45 | −128.25 | −131.74 | −132.60 | −4.14 |
| Gas cost | −2,251.51 | −2,250.71 | −2,250.92 | −2,258.52 | −7.00 |
| Aging cost | −115.39 | −97.20 | −72.34 | −71.08 | +44.31 |
| Voltage penalty | 0.00 | 0.00 | 0.00 | −0.07 | −0.07 |
| **Net profit** | **5,773.60** | **6,160.78** | **6,609.18** | **6,604.66** | **+831.06** |
| Gross reserve rent | 0.00 | 446.79 | 933.19 | 931.53 | +931.53 |
| **RRR** | — | **86.7%** | **89.5%** | **89.2%** | — |
| Haircut | — | 13.3% | 10.5% | 10.8% | — |

Δ is computed from unrounded daily means; component cells are rounded to two decimals, so a displayed Δ can differ by 0.01 from the difference of the displayed cells. Reserve quantity is the hourly capacity summed over the day (MWh/day), which at τ = 1 h equals MW-hours. The identity closes to 10^−6 EUR on every row (Appendix A). The B4 reserve quantity is 64.02 MWh/day (30.83 up, 33.19 down), which at 14.55 EUR/MW/h yields 931.53 EUR/day. B3 sells nearly the same quantity without the network constraint: 30.76 up and 33.38 down, for 933.19 EUR/day.

### C. Anatomy of the Haircut

The B1→B4 column decomposes the 10.8% haircut into five channels. The day-ahead opportunity cost is the largest, −133.56 EUR/day (14.3% of gross rent): energy arbitrage given up while holding reserve. Aging is a credit of +44.31 (4.8%) because cycling falls from 9.62 to 5.92 MWh/day. Imbalance and gas cost 11.15 EUR/day (1.2%), and the voltage penalty is 0.07 (0.01%). Net haircut: 100.47 = 133.56 + 11.15 − 44.31 + 0.07. The rent is not free money and not mostly lost: 89.2% is retained through the trade between arbitrage margin and battery wear.

B2 has a larger haircut (13.3%) because upward reserve displaces discharge without the charge-side benefit of downward reserve. The B3 increment is cheaper (7.8% on its 486.40 gross increment) because it uses the opposite headroom. Two-sided reserve is therefore more than the sum of two one-sided products when battery headroom is asymmetric; the RRR makes that asymmetry visible.

### D. Stability Across Season, Year, and Price Quantile

Fig. 4 shows that the absolute level is not stable. Mean B0 profit is 4,814 EUR/day in spring and 6,955 in summer; it is 3,051 in 2024 and 13,927 in 2022, a factor of 4.6. B4 realizes 87.4–91.0% across seasons, 87.5–91.0% across years, and 88.6–90.0% across price quantiles; B3 realizes 87.5–91.7% and B2 83.9–90.1%. The B4 ratio varies by 3.6 points across the thirteen season/year/quantile groups. The lower B2 tail is the one place where the one-sided product loses more than four points; the share is structural, the euro level is a property of the year and price regime.

![](figures/fig_rrr.png)
**Fig. 4.** Reserve realization ratio by season, year, and day-ahead price quantile for B2, B3, and B4. The vertical axis is truncated at 80–100% to resolve differences; the B2 lower tail reaches 83.9%. Whiskers are omitted; paired daily intervals are in Table IV. The absolute level varies by a factor of 4.6 across years; the two-sided ratio stays within 87–92%.

### E. The Network Rung

The LinDistFlow constraint costs 4.51 EUR/day, or 0.07% of B3 profit. It is statistically detectable (p = 4.9 × 10^−4) and economically negligible. Relative to B3, the network-aware schedule earns 4.41 more in the day-ahead market and 1.66 less in reserve revenue, pays 0.85 more for imbalance, 7.59 more for gas, and 0.07 in voltage penalty, but saves 1.26 of aging, for −4.51. Reserve quantity is essentially unchanged (64.14 to 64.02 MWh/day); the cost is the price of re-dispatching injections and gas.

This is the settlement-side answer only. A 4.51 EUR/day cost is compatible with a binding deliverability constraint because the ladder sells a fixed 1.5 MW and the network can re-dispatch around it. Section IX tests whether that 1.5 MW is deliverable when activated.

### F. Causal-Scenario Replication

The ladder is a controlled ablation, and its scenarios are centred on each delivery day's realized profile. That centring removes forecast error from the rung comparison, but it is information a deployable bid does not have. To test whether the ranking depends on it, we re-solve all 80 days and five rungs with a causal generator: the scenario centre is the previous calendar day's profile, and residual blocks are drawn from up to the 21 calendar days before delivery, so no delivery-day observation enters the scenarios. The causal law is less informed; it is an information-availability stress test, not a second profit forecast.

The level moves: mean B1 profit is 5,906.95 EUR/day, 2.3% above the centred 5,773.60, and B4 is 6,722.29. The CVaR step remains a precisely estimated null (B0→B1 = −0.28 EUR/day [−0.33, −0.23]), and the two reserve steps remain positive on all 80 days. The ratio barely moves: B2 realizes 87.0% (centred 86.7%), B3 89.3% (89.5%), and B4 88.7% (89.2%); aggregate ratios are 86.5%, 89.2%, and 88.6%. The ordering B3 > B4 > B2 and the B3→B4 null (−17.49 EUR/day, inside the 100 EUR/day floor) survive. The euro level is scenario-dependent; the share of the rent that survives is not.

### G. Interaction Effects and the Price of Order

The ladder is a path; the factorial design asks whether the attribution depends on it. The components are CVaR at β = 0.05 (C), two-sided reserve at 1.5 MW (R), and the LinDistFlow rung (N). All eight cells use the shared 20-day subset: B0, B1, B3, and B4 are the main-panel rungs filtered to those days, and the other four are re-solved with the same seeds, K = 50, α = 0.90, and 12 EUR/MWh aging. Table VI reports the cell means.

**TABLE VI**
Two-by-two-by-two factorial cells on the shared 20-day subset (mean net profit, EUR/day)

| C | R | N = 0 | N = 1 |
|---|---|---|---|
| 0 | 0 | 2,664.46 (B0) | 2,661.39 (N_only) |
| 0 | 1 | 3,493.60 (R_only) | 3,490.09 (R_N) |
| 1 | 0 | 2,664.28 (B1) | 2,661.21 (C_N) |
| 1 | 1 | 3,493.41 (B3) | 3,487.88 (B4) |

The value function is the mean daily net profit of the cell, v(S). For three players, the Shapley value of component i is φ_i = Σ_{S⊆N\{i}} |S|!(2−|S|)!/3! [v(S∪{i}) − v(S)]. The reserve marginals are +829.13 at the empty root, +829.14 with C, +828.69 with N, and +826.67 with C and N; the Shapley value is +828.24 EUR/day. The CVaR and network Shapley values are −0.86 and −3.96. The two-root contrast and the Shapley value therefore agree: the reserve effect is first-order and route-independent, and dividing it by three would be wrong. The C×R interaction is +0.003 [−0.008, +0.014] EUR/day and changes sign on 12 of 20 days; the C×N interaction is −2.46 [−5.40, +0.48]. The network effect is −3.07 without C or R and −5.53 with both, below the 100 EUR/day floor at every corner.


---

## VIII. Results II: Dependence, Risk Weight, and Price Regime

### A. Scope of the Sensitivities

The three experiments re-solve the same rungs under a different scenario structure, risk weight, or price regime, with all contrasts paired within day. The 20-day subset is season-balanced but not price-balanced: its mean B1 profit is 2,664.28 EUR/day, less than half the 80-day mean, so only within-subset differences and ratios are used.

### B. The Decision Value of Dependence

At B1 the mean is 2,664.28 EUR/day under joint errors and 2,664.47 under independent errors, a difference of −0.19 [−19.24, 18.86] with p = 0.98. At B4 the difference is −0.20 [−19.31, 18.90], p = 0.98. The tail is equally flat: CVaR differs by −2.73 [−75.85, 70.40] at B1 and −1.80 [−75.71, 72.11] at B4.

The intervals are the result. On this subset the decision value of the generator's dependence assumptions is smaller than ±19 EUR/day in mean profit and ±73 in CVaR, against a mean of about 3,500. The paired SD implied by the interval is about 41 EUR/day, so the 20-day design has 80% power to detect a shift of about 27 EUR/day; smaller effects cannot be excluded. The sign is not stable and the interval includes zero. This is a bounded null, not a claim that dependence is irrelevant: the experiment changes the cross-correlation and shared random-walk factor, not tail dependence, copula choice, or dependence estimated from residuals. With a 1.5 MW cap and recourse re-optimization, the first-stage bid is constrained by headroom and the 5% weight before the dependence structure binds.

### C. The Risk Weight

At β = 0.05 the B4 mean is 3,489.90 and CVaR is 2,999.87. At β = 0.30 the mean falls by 8.90 [−11.12, −6.68] and CVaR rises by 40.16 [30.72, 49.60]. At β = 0.50 the mean falls by 35.96 [−46.94, −24.99] and CVaR rises by 79.72 [57.85, 101.59]. The first 0.25 of weight buys 40 EUR/day of tail protection for 9 of mean profit, a ratio of 4.5; the next 0.20 buys 40 more for 27, a ratio of 1.5. Both mean costs are below the floor, and β = 0.50 costs 1.0% of profit for a 2.7% CVaR gain.

### D. The Price Regime

Table VII reports the four price regimes. The baseline is the mean aFRR rent (14.55 EUR/MW/h) with baseline adders; the median-rent regime cuts the capacity price to 4.85; the reBAP regimes replace the adders with ±148.65 EUR/MWh. Because the adders change the energy-only benchmark as well as B4, B1 is re-solved under the reBAP adders; its mean is 2,620.76 EUR/day. Net rent is always measured against the benchmark solved under the same adders.

The capacity price sets the scale of the rent, not its retention. At the median rent, gross revenue falls from 927.60 to 270.87 EUR/day (−70.8%) and net rent from 825.62 to 240.80 (−70.8%), while RRR moves only from 89.0% to 88.9%. Day-ahead revenue rises by 93.32 and aging cost falls by 21.76, but the net recovery is only 71.90 of the 656.72 lost in reserve revenue.

The imbalance spread changes the composition much less than the capacity price changes the scale. At mean rent, reBAP adders lower absolute profit by 44.14, but 43.52 of that is the benchmark moving; net rent falls by 0.62 and RRR is 89.1%. At median rent, reBAP changes net rent by −0.75 and RRR by −0.3 points. Across all four regimes the ratio stays within 88.6–89.1% (0.5 points) while net rent varies by a factor of 3.4. Comparing the mean-rent reBAP row with baseline B1 would attribute the 43.52 benchmark shift to the reserve product, overstating the spread cost by a factor of 70.

**TABLE VII**
Price-regime sensitivity of B4 on the 20-day subset (EUR/day unless noted; net rent is measured against B1 solved under the same imbalance adders)

| Regime | ρ (EUR/MW/h) | γ_L / γ_S (EUR/MWh) | Profit | Δ profit [95% CI] | Gross rent | Net rent | RRR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 14.55 | −38.61 / +25.44 | 3,489.90 | — | 927.60 | 825.62 | 89.0% |
| Median rent | 4.85 | −38.61 / +25.44 | 2,905.08 | −584.82 [−620.09, −549.55] | 270.87 | 240.80 | 88.9% |
| Median rent, reBAP | 4.85 | −148.65 / +148.65 | 2,860.81 | −629.09 [−656.46, −601.71] | 270.98 | 240.05 | 88.6% |
| Mean rent, reBAP | 14.55 | −148.65 / +148.65 | 3,445.76 | −44.14 [−65.54, −22.74] | 925.61 | 825.00 | 89.1% |

Gas cost is fixed at 68 EUR/MWh in the panel. Re-solving B1 and B4 on the 20-day subset at 30 and 150 EUR/MWh moves B4 profit by +904.48 and −610.34 EUR/day, but the B4−B1 rent moves by only +1.78 and +1.05; gross rent is 927.88, 927.60, and 928.05 EUR/day, so RRR is 89.2%, 89.0%, and 89.1%. The fuel-price level moves profit, not retention; this is a bounded gas-cost sensitivity, not a reconstruction of TTF or EU ETS prices.

### E. What the Sensitivities Bound

The experiments bound dependence at about ±19 EUR/day in mean and ±73 in CVaR, make the risk weight a diminishing trade-off, and leave retention at 88.6–89.1% while the price regime moves rent by a factor of 3.4. None is pooled with the 80-day panel.

### F. Scenario-Count Robustness (K = 100)

The ladder was re-solved at K = 100 on an eight-day subset spanning all four seasons and five years. The B4 mean falls by 6.71 EUR/day, and the B4 RRR rises by 0.20 percentage points; B3 and B2 move by +0.03 and −0.01 points. Daily B4 profit differences are +15.76, +3.67, +27.21, −36.82, +36.36, −105.34, +27.74, and −22.28 EUR/day: the level is not a day-by-day invariant, and one day crosses the 100 EUR/day floor, but the retention ratio is stable. Solve times roughly double, so K = 50 is retained. Scenario-seed dispersion is reported separately in Section VIII-H.

### G. Out-of-Sample Settlement Audit

The 80-day panel is in-sample: each day's scenarios are centered on that day's realized profile. To test whether retention survives a genuinely out-of-sample settlement, we run a separate rolling audit on the archived 2026 panel (82 days, 1 June–21 August 2026), not used in or pooled with the 80-day panel. For each delivery day after a 21-day burn-in (61 days), scenarios use a persistence forecast and residual blocks from earlier days only; B1–B3 are solved at a 0.5 MW contract; the first-stage position and reserve band are frozen and settled on the realized day with a price-blind battery re-dispatch and realized reBAP and aFRR capacity prices. The contract is 0.5 MW rather than Study A's 1.5 MW because 1.5 MW was not physically settleable every day; the audit tests retention at a smaller size.

The frozen B1 plan earns 5,226.51 EUR/day when settled on the realized day, against 6,325.02 EUR/day in the day-ahead plan: the planning-to-settlement gap is 17.4%, because the scenario centre is a persistence forecast rather than the realized profile. The in-sample 80-day mean B1 profit is 5,773.60 EUR/day (Table IV); the OOS figure is lower because settlement uses realized reBAP/aFRR prices and a 0.5 MW contract. OOS B2 adds 98.71 EUR/day [72.66, 124.76] over OOS B1 and OOS B3 adds 347.91 [302.86, 392.96]. The aggregate RRR is 81.4% for B2 and 99.5% for B3; daily means are 87.6% and 101.7%, medians 98.7% and 99.5%, and 10th–90th ranges 8.8–159.9% and 61.2–155.1%. Six of 61 days have a negative B2 delta and two a negative B3 delta. A ratio above 100% is possible because the benchmark is a fixed B1 plan, not the best ex-post plan. The audit supports the median retention result, not a tight 87–92% range: the daily ratio is fat-tailed and the planning-to-settlement gap is material. RRR is a stable central tendency, not a per-day guarantee.

Activation energy is outside the capacity model, so we bound it on the same 61 days. The stress test activates the full 0.5 MW contract for one hour at the peak-load hour and values the energy under two settlement conventions: the observed aFRR *activation-energy* price (`afrr_energy_up`, distinct from the aFRR capacity price) and the realized reBAP. It charges the displaced day-ahead energy, recharges at the cheapest hour with 0.95 one-way efficiency, and applies the 12 EUR/MWh aging charge. Under the aFRR activation-energy price, mean net revenue is 836.71 EUR/day (net cost −836.71), positive on all 61 days; under reBAP, mean net cost is 15.29 EUR/day, positive on 42 days and negative on 19. The sign therefore depends on the settlement convention, and the capacity-only RRR neither systematically under- nor overstates activation value. This is a stress test conditional on one full activation per day, not an activation-frequency model: frequency and duration are not observed, and the plant cannot choose when it is called.

### H. Scenario-Seed Dispersion

The archived panel uses one date-derived seed per day, so a single draw could drive the retention estimate. Re-solving B4 on the same eight days with 20 independent seed offsets (K = 50) gives a mean of 9,146.40 EUR/day, seed means from 9,093.63 to 9,177.94, and a between-seed standard deviation of 23.25 EUR/day (95% CI for the mean 9,135.52–9,157.28). The mean within-day standard deviation is 56.97, and the between-day standard deviation is 7,416.53, so day identity dominates seed noise. Against the archived B1 plan, RRR is 88.6% (range 82.5–92.1%, SD 2.7 pp), close to the 89.2% panel estimate; seed choice does not overturn the retention result.

---

## IX. Results III: Feeder Voltage as a Deliverability Constraint

### A. The Linearized Schedule

The B4 rung is linearized-feasible on all 80 days. The minimum voltage magnitude is 0.9300 pu (2025-05-23) and the maximum is 1.0306 pu (2024-08-13), both inside the 0.93–1.05 planning band. The band is soft, but total slack is 0.0288 pu² over the panel and the penalty is 5.76 EUR, or 0.072 EUR/day. Per scenario-hour-bus entry the slack is at most 2.8 × 10^−7 pu², which is solver tolerance. There are zero hard violations.

A linearized-feasible schedule is not AC-validated. The 0.93 planning band is wider than the 0.95 operating band [42]–[44], and LinDistFlow drops losses and quadratic terms. The next subsection tests whether the contracted 1.5 MW can be activated at the peak hour and over the full day.

### B. The Activation-Headroom Map

Table VIII reports the Newton–Raphson audit at the peak-load hour, and Fig. 5 maps the headroom curves. The archived dispatch is fixed; upward-reserve activation varies from 0 to 1.5 times the contract in steps of 0.5, and the four DER configurations vary from no DER to the full portfolio with reactive control. A point is feasible if every bus stays within 0.95–1.05 pu and no branch is overloaded.

**TABLE VIII**
Newton–Raphson activation audit of the Study A plant on the IEEE 33-bus feeder at the peak-load hour of the archived M4 dispatch (K = 5; voltage in pu; violations count buses outside 0.95–1.05)

| DER configuration | 0 × | 0.5 × | 1.0 × | 1.5 × | Tested H |
|---|---|---|---|---|---|
| None | 0.8936 (9) | 0.9057 (7) | 0.9171 (5) | 0.9280 (2) | 0 |
| PV | 0.9316 (0) | 0.9421 (0) | 0.9522 (0) | 0.9619 (3) | 0.67 |
| PV + wind | 0.9366 (0) | 0.9470 (0) | 0.9570 (0) | 0.9667 (3) | 0.67 |
| All DER + Q | 0.9572 (0) | 0.9675 (0) | 0.9773 (0) | 0.9867 (0) | 1.00 |

The values are minimum |V|; the number in parentheses counts bus violations. The maximum |V| at full activation is 1.0000, 1.0344, 1.0372, and 1.0282 for the four configurations; at 1.5× activation, PV and PV+wind reach 1.0538 and 1.0565 and violate the upper band.

Three results follow. The feeder cannot serve the peak load without DER: the no-DER case violates the lower band even at zero activation (0.8936 pu), and activation improves voltage only by injecting power. At 1.0× activation, PV, PV+wind, and the full portfolio are deliverable. At 1.5×, PV and PV+wind overvoltage while the full portfolio with reactive control remains feasible. Tested headroom is 0.67 for PV-only or PV+wind, 1.00 for the full portfolio, and zero for no DER.

The peak-hour table is a snapshot, not a daily guarantee. Repeating the NR check at every hour of the archived five-scenario dispatch, at actual, 60%, and 40% load, gives 1,800 audited points. At actual load the no-activation case is clean (0/120 voltage violations, 0/120 overloads). At 1.0× upward activation, 119 of 120 scenario-hours have no voltage violation, but one branch overloads at hour 13 and two at hour 14 in the same scenario, and the maximum reaches 1.0507 pu at hour 14. At 1.5×, 15/120 scenario-hours violate (hours 9 and 11–15, up to 1.0675 pu) and 11 overload. Downward 1.0× is clean; 1.5× violates 41/120 night hours (0–5 and 20–23) and falls to 0.9085 pu. At 60% and 40% load, reverse flow stresses the feeder without activation: 0/120 and 2/120 scenario-hours violate voltage, and 2/120 and 11/120 overload; upward activation adds 25/120 and 37/120 voltage violations at 1.0×.

This is a deliverability statement, not a settlement statement. The same 1.5 MW contract has a different physical value depending on the fleet: PV alone delivers 1.0× but not 1.5× at the peak hour, while the full portfolio delivers 1.5× because reactive control and the battery absorb the overvoltage. RRR prices the contract in settlement; H prices it in physics. Both refer to the Study A portfolio on the IEEE 33-bus feeder, but they cannot be multiplied into a daily euro forecast, because H is a peak-hour fraction and the 24-hour audit counts scenario-hours rather than capacity. The composed question is answered below as an index, not a new headline.

The composed retention index for the full portfolio at 1.0× activation multiplies settlement retention by the violation-free fraction of the 24-hour audit. RRR = 89.2% retains 831.06 of the 931.53 EUR/day gross rent (haircut 100.47), and the audit finds 118 of 120 scenario-points free of voltage violation and overload. The two failures are the unique scenario-hours 13 and 14 (one voltage violation at hour 14, two overloads at 13–14), not four independent failures. This is one archived dispatch, not a multi-day or N−1 study. The composed index is 0.892 × 0.983 = 0.877: about 87.7% of gross reserve rent survives both the settlement haircuts and the physical screen.

![](figures/fig_acmap.png)
**Fig. 5.** Activation-headroom map at the peak-load hour. Each curve is one DER configuration; the shaded band is the 0.95–1.05 pu operating range. The full portfolio with reactive control remains feasible at 1.5 × activation at this hour; PV and PV+wind exceed 1.05 pu.

### C. The Feeder Ablation After Correcting the Baseline

Table IX reports the seven-day feeder ablation. The raw aging effect is 90.10 EUR/day: F-B2 costs −5,104.69 and the uncorrected F-B1b costs −5,194.79. The uncorrected baseline charges and discharges 10.99 MWh/day simultaneously, which is physically inadmissible; 68.11 of the 90.10 is the value of removing that throughput, not the value of aging pricing. Re-solving with a lexicographic throughput stage gives F-B1b\* at −5,126.68. The admissible aging effect is 21.99 EUR/day, 76% smaller than the raw figure; it is below the 100 EUR/day floor, so it is a bound, not a finding.

**TABLE IX**
Study B seven-day feeder ablation (EUR/day; violations in bus-hours/day)

| Model | Net cost | Δ vs F-B1b\* | Violations | Note |
|---|---:|---:|---:|---|
| F-B1b (raw) | −5,194.79 | −68.11 | 242 | 10.99 MWh/day charge–discharge overlap |
| F-B1b\* (corrected) | −5,126.68 | 0.00 | 242 | lexicographic throughput stage |
| F-B2 (aging priced) | −5,104.69 | +21.99 | 276 | admissible aging effect |
| F-P1 (P–Q correction) | −5,109.00 | +17.68 | 0 (linearized) | NR check below |

Violations rise from 242 to 276 bus-hours/day when aging is priced, even after the baseline is corrected. The direction of the raw comparison survives; the magnitude does not, because the raw 90.10 overstates the admissible effect by a factor of 4.1.

The P–Q correction removes all 276 linearized violations for 4.31 EUR/day, but the Newton–Raphson check places the schedule at 0.9261–0.9277 pu, below the 0.93 planning floor. The linearized model is feasible and the AC model is not. An AC-equation solution of the reported kind that clears the 0.93 planning floor costs 5.40 EUR/day and gives 0.9338–0.9344 pu; it remains below the 0.95 operating band. The paper therefore reports both bands and does not present any such setpoint as AC-operational or as an acceptance of the operating band.

### D. Two Independent Tests of One Protocol

Study A and Study B are not pooled: different plants (5 MW market portfolio versus 1.2 MW feeder fleet), windows (80 versus seven days), and objectives (profit versus net cost). They share the protocol, the IEEE 33-bus feeder, and the deliverability question. Study A embeds the portfolio at buses 6, 7, 8, 16, 18, 24, 30, 31, and 33; Study B isolates baseline admissibility and the linearized-to-AC gap. The network rung costs 4.51 EUR/day because the feeder has headroom at those sites, while the activation audit shows that the same headroom is finite and DER-dependent. The claim is not that the network is cheap in general, but that here settlement cost is small while deliverability binds first under a larger contract or weaker DER mix.

---

## X. Discussion

### A. What the Rent Metric Adds

RRR has a practical consequence. A VPP reporting only gross capacity revenue overstates a reserve product by the haircut: 10.8% at the mean aFRR price and 11.1% at the median. The haircut is stable, but the rent is not: cutting the capacity price to its median removes 70.8% of both gross and net reserve rent. Net profit cannot say whether a change came from the capacity price, energy margin, battery wear, or network; RRR and its decomposition separate these channels. The ratio also makes years comparable: 2022 earns 13,927 EUR/day at B0 and 2024 earns 3,051, but the share surviving is 89.5% (B3) and 89.2% (B4).

The ratio is not universal: it is a property of the plant, product, and settlement regime. A larger battery would have a different opportunity cost; a smaller one might not sell two-sided reserve. The protocol transfers; the number does not.

### B. Voltage as a Deliverability Constraint

The network result has two layers that must not be conflated. In settlement, the LinDistFlow rung costs 4.51 EUR/day, small enough to be missed by a materiality test. In physics, the same contract has finite activation headroom at the peak hour: 0.67 for a PV-only or PV+wind fleet, 1.00 for the full portfolio with reactive control. The 24-hour audit shows that the 1.0× margin has no voltage violation in 119 of 120 scenario-hours but overloads a branch at hours 13–14, while 1.5× is not deliverable. Reporting only 4.51 EUR/day would miss the constraint; reporting only the peak-hour AC result would overstate the daily margin.

This connects to the German regulatory debate: reactive-power provision and curtailment are compensated under §14a of the Energy Industry Act [47], and the 5.40 EUR/day setpoint correction is the kind of cost such a mechanism would cover. The paper supplies the two quantities a tariff would need: settlement cost and physical headroom.

### C. Validity Scope and Limitations

The generator is parametric and centered on each day's realized profile: it measures error dispersion and dependence, not forecast skill, so absolute profits are optimistic. The dependence experiment uses 20 days, so its mean interval is about ±19 EUR/day and a small effect could be missed; scenario-seed dispersion is reported in Section VIII-H. The out-of-sample audit uses a 0.5 MW contract on a 2026 panel and a price-blind re-dispatch; it is not a second 1.5 MW sample, and its daily RRR is fat-tailed. Reserve is a capacity product: activation energy is stress-tested but not optimized, and no N−5 criterion is modeled. The 80-day reserve prices are proxies, not cleared settlements; gas is fixed at 68 EUR/MWh, and the 30/150 EUR/MWh sensitivity in Section VIII-D does not reconstruct time-varying TTF or EU ETS prices, so the 2022 level is not re-estimated under a time-varying fuel price. The AC audit is one archived dispatch, one day, and five scenarios; the 24-hour extension is not an N−5 or multi-day dispatch, and the 60%/40% load cases are stress tests. The 28-check contract was re-executed on the 400-row export: 25 pass, one fails on missing run-level provenance, and two are not evaluable; the one-day ladder passes 26/28 at probe level.

### D. Component Prioritization Under a Modeling Budget

Each component is priced against the modeling cost it would add. On the 80-day panel, with a fixed scenario and solver budget, the observed effects are:

| Component | Observed effect | Paired 95% CI | vs 100 EUR/day floor | Modeling cost of the component |
|---|---:|---:|---:|---|
| Reserve product (B1→B3) | +835.57 | [+812.25, +858.89] | above: material | +1 capacity dimension (two-sided headroom); economic step ≈ +836 |
| Network constraint (B3→B4) | −4.51 | [−6.98, −2.04] | below: settlement null | linearized feasibility + NR acceptance; settlement cost 4.51 EUR/day |
| Risk appetite, CVaR (B0→B1) | −0.14 | [−0.16, −0.12] | below: settlement null | +tail dimension; β = 0.30/0.50 buys tail protection for ≤35.96 EUR/day mean |
| Dependence stress (joint vs independent) | −0.19 | [−19.24, 18.86] | below: bounded | scenario-family change; no economic model attached |
| Battery aging (F-B2) | +21.99 | — | below: post-correction | baseline admissibility correction first; raw 90.10 overstates by 68.11 |

Reserve is the only component whose economic step clears the floor; the factorial re-run gives +828.24 EUR/day, so the estimate is stable across routes. The network constraint is cheap in settlement (4.51 EUR/day) but carries an acceptance burden: AC audit, 5.40 EUR/day setpoint correction, and DER-dependent headroom of 0.67–1.00.



### E. Reversal Conditions

Every bounded or null result carries the condition under which it would reverse. For the risk-weight sweep, the mean-profit cost of the CVaR step is linear in the tested range, so the two-sided 100 EUR/day mean-cost floor would be crossed near β ≈ 0.97. For the dependence contrast, the 20-day intervals bound the effect at ±19 EUR/day in mean profit and ±73 in CVaR; a contrast beyond those bounds would be material and would reverse the bounded null. For the network rung, the settlement-cost null (4.51 EUR/day) applies to the 1.5 MW contract and the archived fleet; the 1.0× audit shows the deliverable margin is finite and fleet-dependent, so the null does not extend to a larger contract. For the aging effect, 21.99 EUR/day applies to the corrected baseline family of Study B; an alternative correction method would be needed for a different magnitude.

---

## XI. Conclusion

Reserve capacity is usually valued at its gross payment, but in a controlled ablation on 80 German day profiles a VPP keeps about 89% after opportunity cost, imbalance, gas, aging, and network settlement. In sample, the ratio is stable across seasons, years, price quantiles, and four price regimes even when profit varies by a factor of 4.6; out of sample, the central tendency survives but the daily range does not.

Three findings follow. Two-sided reserve is worth more than the sum of one-sided increments when battery headroom is asymmetric; the network constraint costs 4.51 EUR/day in settlement while the AC audit shows peak-hour headroom of 0.67 (PV-only) and 1.00 (full portfolio); and the corrected feeder ablation reduces the aging effect from 90.10 to 21.99 EUR/day, so 76% of the raw headline was inadmissible throughput.

The dependence result is a bounded null, and the 5% CVaR weight is a precisely estimated zero. Raising the weight to 30–50% buys tail protection at a mean cost below the materiality floor; out of sample, the median daily ratio remains 98.7% (B2) and 99.5% (B3). The composed retention index reports that about 87.7% of gross reserve rent survives both the settlement haircuts and the physical screen at the 1.0× activation audit. Future work should replace the bounded activation stress test with an activation-frequency model and add N−1 deliverability and a multi-day AC dispatch.

## Appendix A. Settlement Identity

The decomposition of Table V is an identity, not a regression. Summing (9) over hours and scenarios, dividing by K, and subtracting the mean voltage penalty gives

$$
\bar\Pi = \underbrace{\sum_t \pi_t x_t}_{\text{DA}}
+ \underbrace{\sum_t\left(\rho^{up}_t r^{up}_t+\rho^{dn}_t r^{dn}_t\right)}_{\text{reserve}}
+ \underbrace{\frac{1}{K}\sum_s\sum_t\left(\lambda^{L}_t u^{+}_{s,t}-\lambda^{S}_t u^{-}_{s,t}\right)}_{\text{imbalance}}
- \underbrace{\sum_t c_g \bar g_t}_{\text{gas}}
- \underbrace{c_{deg}\overline{\sum_t(p^c_{s,t}+p^d_{s,t})}}_{\text{aging}}
- \underbrace{\bar\Pi^{V}}_{\text{voltage}},
\tag{A.1}
$$

where \(\bar\Pi^{V}\) is the mean voltage-band penalty. The exported rows satisfy (A.1) to 10^−6 EUR. The hourly energy balance (2)–(3) is satisfied to a maximum residual of 4.3 × 10^−15 MWh over the 400 rows. The signs follow the convention that costs are negative: gas and aging are costs, reserve is revenue, and imbalance is a cost when the short position is penalized more than the long position is rewarded.

## Appendix B. Tail-Count Arithmetic

With K equiprobable scenarios, the empirical tail of CVaR contains \(k^{*}=\mathrm{round}(K(1-\alpha))\) draws. The panel uses α = 0.90 and K = 50, where \(K(1-\alpha)=4.999999999999999\) and both rounding and ceiling return five. At α = 0.95 and K = 100, \(K(1-\alpha)=5.000000000000004\) and a naive ceiling returns six, so the exported tail count is checked against (14) on every row; no row fails.

## Appendix C. Reproducibility Manifest

**TABLE X**
Run inputs and outputs

| Item | Value |
|---|---|
| Run label | U80-20261123 |
| Panel | 80 days, 400 rows, 2021-01-05 to 2025-12-17 |
| Design | 20 days/season, 20 days/quantile, 16 days/year; K = 50; α = 0.90; β = 0.05 |
| Interaction design | 2×2×2 over CVaR, reserve, LinDistFlow; all eight cells in Table VI; Sections VI-G and VII-G |
| Causal replication | 80 days, 400 LPs (`run_causal_panel.py`); B0 5,907.23 / B1 5,906.95 / B2 6,293.71 / B3 6,739.79 / B4 6,722.29 EUR/day |
| Fuel sensitivity | 20 days × 3 gas prices (30/68/150 EUR/MWh) × B1/B4; 120 LPs (`run_fuel_sensitivity.py`) |
| Seed dispersion | 20 seed offsets × 8 days, B4; K = 50 (`run_seed_dispersion.py`) |
| Data | SMARD DE-LU day-ahead, PV, wind, load, 2021–2025 [27], [28]; accessed Oct. 2026 |
| Reserve anchor | German aFRR capacity, 6–19 Aug. 2026: mean 14.55, median 4.85 EUR/MW/h [30] |
| Imbalance anchor | reBAP–DA interquartile adders −38.61/+25.44 EUR/MWh [29] |
| Scenario generator | `build_scenario_panel`; per-day seed = SHA-256(date) mod 100,000 |
| Solver and hardware | HiGHS [31] via Pyomo 6.10.1 [50], Python 3.14.7; Intel i7-8550U, 16 GB RAM |
| Solve outcome | 400/400 optimal; mean 40.9 s; max 274.1 s; balance residual 4.3 × 10^−15 MWh |
| File hashes | panel 92ce2648…; config c13edf14…; model a486ce66…; loader 1684ee31…; runner 34cdb8f6… |
| AC audit | 16 peak-hour points (48 computed + 1 reference), M4 dispatch, K = 5; 24-hour audit 1,800 points; NR, 12.66 kV, 10 MVA, 10^−8 pu, 50 iterations |
| Out-of-sample audit | 61 delivery days, 22 Jun–21 Aug 2026; 0.5 MW; K = 50; W = 21; seed 42; realized reBAP/aFRR |
| Feeder study | 6 configurations × 7 days = 42 programs; K = 12; 6–12 Apr. 2026 |
| Code | GitHub tag v1.3-2026-12-03 [51] |

The 20-day block (80 joint/independent LPs, 40 risk-weight LPs, 60 price-regime LPs) and the OOS audit (`v2_rolling_oos.py`) are archived with the panel. The causal-replication block (`run_causal_panel.py`, `output/causal/`) and the interaction block (`run_interactions.py`, `revision/interactions/`) are archived separately; the interaction block reuses the panel's day selection, scaling, seeds, and model family, and its contrasts are paired within day. No public Zenodo DOI has been minted; the GitHub tag is the archival reference, and the hashes allow an independent rebuild.

---
