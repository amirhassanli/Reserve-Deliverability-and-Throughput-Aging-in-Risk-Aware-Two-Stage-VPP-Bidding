---
title: "Reserve Rent, Forecast Coverage, and Feeder Voltage: A Controlled Ablation of Virtual Power Plant Scheduling"
author:
  - "Amir Hassanli"
  - "Ali Reza Abbasi"
date: "November 28, 2026"
---

<div align="center">

**Amir Hassanli and Ali Reza Abbasi**

Institute of Energy Systems, Technical University of Berlin, 10623 Berlin, Germany

</div>

# Abstract

Virtual power plants (VPPs) commit day-ahead energy and reserve before load and renewable output are realized, and the schedule must remain deliverable in the market and on the feeder. This paper asks which component of a VPP scheduling model produces the observed profit and separates market composition from reliability logic. A single Pyomo model is evaluated in two controlled experiments on an 80-day German panel spanning 2021–2025 and four seasons. In the first, B0–B4 add one layer at a time: CVaR, upward reserve, downward reserve, and a LinDistFlow feeder model. The equal-weight mean rises from 5,773.7 to 6,604.7 EUR/day (+14.4%). Upward reserve adds 387.2 EUR/day and downward reserve 448.4, whereas the feeder layer costs 4.5 EUR/day (0.08%): statistically detectable but economically negligible. In the second, T0–T3 add conformal reserve calibration, an endogenous reputation score, and Wasserstein DRO on a rolling four-hour protocol. Conformal bidding raises realized coverage from 0.713 to 0.978; reputation adds 237.6 EUR/day; DRO costs 33.2 EUR/day while raising CVaR by 2.2. Voltage stays within 0.930–1.031 pu, with soft slack on 5 of 80 days and no hard violations. We report paired tests, block-bootstrap intervals, and a complete settlement decomposition, and we state the limits: the panel is stratified, the imbalance adders are a 2026 proxy, and the feeder is linearized.

**Keywords—** Virtual power plant, day-ahead market, reserve, conditional value-at-risk, distributionally robust optimization, conformal prediction, LinDistFlow, controlled ablation.

# I. Introduction

A virtual power plant aggregates distributed energy resources and bids them into wholesale markets as one portfolio. The portfolio has three coupled decisions: how much energy to sell day-ahead, how much upward and downward reserve to offer, and whether the resulting injection profile is admissible on the distribution feeder that hosts the resources. The three decisions interact. Reserve capacity consumes battery headroom that could otherwise be used for energy arbitrage; a feeder voltage limit can force a different dispatch; and a risk measure can change the reserve bid even when the expected price is unchanged. A comparison that changes two of these dimensions at once cannot identify which one produced the difference.

This attribution problem is not cosmetic. VPP studies often report a single profit improvement after adding a bundle of features—risk aversion, reserve, a network model, a learning layer—and attribute the whole difference to the bundle. The reader cannot tell whether the gain came from the reserve rent, from a better forecast, from the risk measure, or from the fact that the model was allowed to trade in a new market. The problem is compounded when the evaluation panel is small, when the confidence interval is computed as if the days were independent draws, or when the settlement decomposition contains a residual category that absorbs the error.

This paper addresses the attribution problem with two controlled experiments built on one model family. The first experiment, B0–B4, is a market-composition ladder. B0 is an expected-value model with day-ahead energy, a gas generator, a battery, and linear throughput degradation. B1 adds a CVaR term. B2 adds upward reserve capacity with power and energy headroom. B3 adds downward reserve, so that the model sells a two-sided product. B4 adds the feeder layer: LinDistFlow voltage constraints, inverter reactive-power capability, and activation-robust voltage limits for the reserve product. Each rung adds one modeling layer, and every rung is solved on the same day, with the same scenario set and the same known day-ahead price.

The second experiment, T0–T3, is a reliability ladder on a rolling four-hour protocol. T0 sells a fixed 1.5 MW reserve contract. T1 replaces the fixed contract with a split-conformal band calibrated on the previous 30 days of persistence errors. T2 adds an endogenous reputation score that adjusts the reserve premium. T3 adds a Wasserstein-1 DRO layer on the mean profit, with a CVaR floor carried over from T2. This experiment answers a different question from B0–B4: not how much reserve rent a market layer creates, but whether the reserve offer tracks realized forecast errors and how a reliability premium and a robustness radius change the economics.

The separation matters because the two experiments have different information sets. The B ladder is an ex-post structural ablation: its scenarios are centered on the realized day profile, so its absolute profit is not a forecast-based trading profit. The T ladder uses a persistence forecast and only past calibration errors, so its coverage is a genuine out-of-sample reliability measurement, although the evaluation days themselves were selected ex post. We state this distinction explicitly rather than describing the whole study as “chronological out-of-sample.”

The contributions are four. First, we provide a five-rung market-composition ladder in which the reserve and network layers are separated, and a four-rung reliability ladder in which conformal calibration, reputation, and DRO are separated. Second, we report the full settlement decomposition of the final model with no residual plug: day-ahead energy, reserve capacity, imbalance, degradation, gas, and the voltage penalty sum exactly to net profit. Third, we report paired day-level tests, sign-flip tests, circular block-bootstrap intervals, Holm correction, and effect sizes, together with risk metrics that go beyond the mean. Fourth, we bound the claims: the feeder evidence is linearized, the imbalance settlement is a two-price proxy calibrated on a later window, the panel is stratified rather than random, and the B ladder is not a forecast-based backtest.

The main findings are as follows. The equal-weight panel mean rises from 5,774 EUR/day at B0 to 6,605 EUR/day at B4, a gain of 831 EUR/day or 14.4%. Almost all of the gain is reserve rent: upward reserve adds 387 EUR/day and downward reserve adds 448 EUR/day. The feeder layer reduces mean profit by 4.5 EUR/day (0.08%); the reduction is statistically detectable because the paired differences are small and consistent, but it is economically negligible. CVaR at β = 0.05 costs 0.14 EUR/day of mean profit and improves the scenario CVaR by 5.5 EUR/day; the tail effect is real but small at this weight. In the reliability experiment, conformal bidding raises activation coverage from 0.713 to 0.978, reputation adds 238 EUR/day, and DRO reduces mean profit by 33 EUR/day while raising CVaR by 2.2 EUR/day. The feeder voltage remains between 0.930 and 1.031 pu; soft slack is active on 5 of 80 days, the total slack is 0.029 pu², and there are no hard violations.

The rest of the paper is organized as follows. Section II reviews related work and positions the two experiments. Section III presents the model, the two ladders, the data panel, and the inference procedure. Section IV reports the results and discusses what they do and do not establish. Section V concludes.

# II. Related Work

## A. VPP aggregation and market participation

The VPP concept was introduced as a way to make distributed resources visible and controllable at the system level. Pudjianto, Ramsay, and Strbac describe a VPP as a dispatchable aggregation with a central control layer that coordinates distributed generation, storage, and controllable load [1]. Naval and Yusta review the subsequent literature and distinguish commercial VPPs, which trade energy and services, from technical VPPs, which provide network support [2]. Koraki and Strunz develop a service-centric VPP that integrates wind, solar, storage, and load and offers services to both markets and distribution networks [3]. Pandžić et al. formulate a stochastic offering model for a VPP and show how scenario-based optimization can coordinate a portfolio of distributed resources [4].

These works establish the portfolio logic but do not isolate the marginal value of individual market layers. A VPP offering model typically includes energy, reserve, and sometimes network constraints in one formulation, and the reported profit is the profit of the whole formulation. The B0–B4 ladder in this paper is a response to that gap: it holds the portfolio, the scenario set, and the day-ahead price fixed and changes one market or network layer at a time.

## B. Risk-averse and distributionally robust bidding

The risk-averse bidding literature builds on the Rockafellar–Uryasev formulation of conditional value-at-risk [5], [6]. Conejo, Carrión, and Morales provide a unified treatment of stochastic programming in electricity markets, including scenario generation, risk measures, and equilibrium models [7]. Morales et al. extend the treatment to renewable integration, covering forecast uncertainty, balancing markets, and stochastic unit commitment [8].

Distributionally robust optimization replaces a single empirical distribution with an ambiguity set. Mohajerin Esfahani and Kuhn derive tractable reformulations for Wasserstein balls and give finite-sample performance guarantees [9]. Gao and Kleywegt establish asymptotic consistency and convergence rates for Wasserstein DRO [10]. Zhao and Guan develop a data-driven risk-averse formulation with a Wasserstein metric [11]. Blanchet and Murthy quantify distributional model risk through optimal transport [12]. Kuhn et al. survey the theory and its use in machine learning [13].

The DRO layer in this paper follows the dual form of [9] and [10]. It is deliberately placed in the T ladder rather than in B0–B4, because the B ladder is a market-composition experiment and the DRO radius is a reliability parameter. Mixing the two would recreate the attribution problem that the paper is trying to solve.

## C. Conformal reliability and reserve deliverability

Conformal prediction provides distribution-free coverage under exchangeability. Vovk, Gammerman, and Shafer introduce the framework [14]. Lei et al. develop distribution-free predictive inference for regression [15], and Barber et al. extend the jackknife to the jackknife+ [16]. Angelopoulos and Bates give a tutorial that emphasizes the difference between marginal and conditional coverage [17].

Reserve deliverability is a separate question from forecast coverage. A reserve product is deliverable only if the portfolio has the power and energy headroom to activate it, and if the activation does not violate the feeder voltage band. The T ladder measures coverage as the fraction of hours in which the realized net-power error lies inside the offered up/down band. That is an empirical activation-coverage proxy, not a settlement of actual aFRR activations. The B ladder enforces power and energy headroom as hard constraints and, at B4, adds activation-robust voltage constraints. Neither ladder reconstructs the German aFRR activation process.

## D. Feeder constraints and voltage

The IEEE 33-bus feeder is a standard radial test system [18]. Baran and Wu introduce the network and the reconfiguration problem; the line and load data are widely used as a benchmark. Farivar and Low develop the branch-flow model and its convex relaxations [19]. Gan et al. prove exactness of the convex relaxation for radial networks under mild conditions [20]. Ghosh, Rahman, and Pipattanasomporn show how PV inverters can regulate voltage through active-power curtailment and reactive-power injection [21].

LinDistFlow is a linear approximation of the branch-flow equations. It is exact for radial networks under the assumptions that losses are small and that the voltage profile is close to nominal. It is not a substitute for an AC power-flow check. This paper uses LinDistFlow to keep the stochastic program tractable and reports the resulting voltage envelope; it does not claim AC feasibility. The distinction is stated in the limitations.

## E. Reserve economics, degradation, and imbalance settlement

The economics of reserve are shaped by the opportunity cost of capacity. Hirth shows that the market value of variable renewables declines as their share rises, because their output is correlated across the fleet [22]. Hirth and Ziegenhagen link balancing power to variable renewables through three channels: the need for reserve, the cost of reserve, and the effect of reserve on market prices [23]. Ocker and Ehrhart document the “German paradox” in which high reserve prices coexist with low activation [24]. Keles et al. analyze design options for the German electricity market, including the interaction between energy and reserve markets [25].

Battery degradation is a real cost of reserve provision. Xu et al. model lithium-ion degradation for cell-life assessment [26]. Shi et al. show that joint optimization of peak shaving and frequency regulation can produce superlinear gains when degradation is priced [27]. This paper uses a linear throughput cost of 12 EUR/MWh, which is a reduced-form approximation, not a electrochemical degradation model.

Imbalance settlement is the most fragile part of the data. The German reBAP is a 15-minute imbalance price that can be positive or negative [36]. This paper does not reconstruct it for 2021–2025. Instead, it uses a two-price proxy with adders on the day-ahead price, calibrated to the interquartile range of the hourly reBAP–DA spread in a September 2026 window. The proxy is a scenario device, not a historical settlement model, and Section IV-H quantifies its effect.

## F. Reputation and repeated reliability

Reputation systems aggregate past behavior into a score that can be used to price a future relationship. Resnick et al. describe the design dimensions of reputation systems [28]. Jøsang, Ismail, and Boyd survey trust and reputation systems for online services [29]. In electricity markets, reputation-like mechanisms appear in capacity accreditation and in performance penalties for reserve. This paper uses a simple mean-reverting score with a bounded premium. The score is a proposed mechanism, not an observed market rule, and the T2 result should be read as the value of the mechanism under the stated parameters.

## G. Positioning and comparative table

Table I compares the approach families along five dimensions: uncertainty model, risk measure, reserve treatment, network model, and evaluation scale. The table is deliberately coarse. It is not a claim that each cited paper lacks a feature; it identifies the feature that the paper contributes and the feature that this paper adds.

**TABLE I — Positioning of representative VPP and methodology literature.**

| Framework | Uncertainty | Risk | Reserve | Network | Evaluation |
|---|---|---|---|---|---|
| Pudjianto et al. [1] | Technical aggregation | — | Services | Distribution control | Concept and case study |
| Pandžić et al. [4] | Scenario-based | CVaR | Energy portfolio | — | Single-day case |
| Koraki and Strunz [3] | Scenario/services | — | Market and network services | Distribution services | Case study |
| Mohajerin Esfahani and Kuhn [9] | Wasserstein ball | DRO | — | — | Methodology |
| Lei et al. [15] | Conformal | Coverage | — | — | Methodology |
| Farivar and Low [19] | — | — | — | LinDistFlow | Methodology |
| This paper | Scenario + empirical errors | CVaR + DRO | Two-sided, deliverability-constrained | LinDistFlow + activation-robust voltage | 80 days, 5 years, 4 seasons, 5 + 4 rungs |

The table makes the gap visible. The VPP papers model a portfolio but not a one-layer-at-a-time decomposition. The methodology papers provide a risk or coverage guarantee but not a market-and-feeder evaluation. The network papers provide a feeder model but not a reserve-market experiment. This paper combines the three in a single reproducible panel, but it does so with explicit limits: the B ladder is ex post, the T ladder is a rolling proxy, and the feeder is linearized.

# III. Proposed Methodology

## A. Scope, notation, and market timing

The model represents a VPP that owns or contracts a PV plant, a wind plant, a battery, and a gas generator. The VPP is a net generator: the feeder load is exogenous and enters the network constraints, but it is not the VPP’s market obligation. A load-serving VPP can be represented by adding the load to the market balance; the present results do not include that case.

Time is discrete in hourly steps, \(t \in \mathcal{T} = \{1,\ldots,24\}\). Scenarios are indexed by \(s \in \mathcal{S} = \{1,\ldots,K\}\), with \(K=50\). Battery units are indexed by \(b \in \mathcal{B}\), buses by \(n \in \mathcal{N} = \{1,\ldots,33\}\), and lines by \(\ell \in \mathcal{L}\). Table II summarizes the symbols.

[Figure 1: Architecture of the unified model. The B ladder and the T ladder share the scenario generator, the market-grid model, and the settlement identity; they differ in information set, reserve treatment, and risk layer.]

**TABLE II — Nomenclature.**

| Symbol | Meaning |
|---|---|
| \(\pi_t\) | Day-ahead price, EUR/MWh (known parameter) |
| \(\rho^{res}\) | Reserve capacity price, EUR/MW/h |
| \(p^{da}_t\) | Net day-ahead position, MW (positive = sold) |
| \(r^{up}_t, r^{dn}_t\) | Upward and downward reserve capacity, MW |
| \(p^{ch}_{b,s,t}, p^{dch}_{b,s,t}\) | Battery charge and discharge, MW |
| \(p^{gas}_{s,t}\) | Gas generation, MW |
| \(e^{long}_{s,t}, e^{short}_{s,t}\) | Long and short imbalance, MWh |
| \(SOC_{b,s,t}\) | State of charge, MWh |
| \(v_{s,t,n}\) | Squared voltage magnitude, pu² |
| \(s^{lo}_{s,t,n}, s^{hi}_{s,t,n}\) | Voltage-band slacks, pu² |
| \(\Pi_s\) | Scenario profit, EUR/day |
| \(\eta, \xi_s\) | CVaR auxiliary variables |
| \(\lambda, t_i\) | DRO dual variables |
| \(R\) | Reputation score |

The day-ahead price is treated as a known parameter in this model. This is a deliberate simplification: the model is an ex-post scheduling and dispatch optimization, not a genuine day-ahead bidding model. In a real German day-ahead market, participants submit bids before gate closure, and the clearing price is determined after the auction. A true bidding model would treat the day-ahead price as a random variable or forecast, enforce non-anticipativity constraints, and evaluate the schedule against the realized clearing price. The present model instead optimizes against the realized hourly price, which removes price risk but also removes the value of forecasting. The results should therefore be read as an upper bound on the scheduling value of the portfolio, not as a trading profit. The same caveat applies to the reserve price, which is also a proxy. The T ladder, by contrast, uses a persistence forecast and only past calibration errors, so its coverage is a genuine out-of-sample reliability measurement, although the evaluation days themselves were selected ex post. We state this distinction explicitly rather than describing the whole study as "chronological out-of-sample."

## B. Market balance and settlement

The market balance for scenario \(s\) and hour \(t\) is

$$
p^{gas}_{s,t} + p^{dch}_{s,t} - p^{ch}_{s,t} + p^{pv}_{s,t} + p^{wind}_{s,t} - p^{curt}_{s,t} - e^{long}_{s,t} + e^{short}_{s,t} = p^{da}_t . \qquad \text{(1)}
$$

All terms are in MW. \(p^{dch}_{s,t} = \sum_b p^{dch}_{b,s,t}\) and \(p^{ch}_{s,t} = \sum_b p^{ch}_{b,s,t}\). The curtailment term is \(p^{curt}_{s,t} = p^{curt,pv}_{s,t} + p^{curt,wind}_{s,t}\). A positive \(p^{da}_t\) means the VPP sells energy; a negative value means it buys. The imbalance variables are nonnegative and mutually exclusive in the sense that their sum is bounded, so the model cannot book a long and a short position at the same hour.

The day-ahead revenue is

$$
R^{da} = \sum_{t \in \mathcal{T}} \pi_t p^{da}_t . \qquad \text{(2)}
$$

The reserve revenue includes the capacity price and the reputation premium:

$$
R^{res} = \sum_{t \in \mathcal{T}} \left[ \rho^{res} + \kappa (R-1) \right] \left( r^{up}_t + r^{dn}_t \right) . \qquad \text{(3)}
$$

The premium is zero in the B ladder, where \(R=1\) and \(\kappa=0\). In the T ladder, \(\kappa = 14.55\) EUR/MW/h and \(R\) evolves as described in Section III-I.

The imbalance cost is

$$
C^{imb}_s = \sum_{t \in \mathcal{T}} \left[ (\pi_t + g_S) e^{short}_{s,t} - (\pi_t + g_L) e^{long}_{s,t} \right] , \qquad \text{(4)}
$$

with \(g_L < 0\) and \(g_S > 0\). A long position is sold at a price below the day-ahead price; a short position is bought at a price above it. The adders are \(g_L = -38.61\) EUR/MWh and \(g_S = +25.44\) EUR/MWh in the main panel. Section IV-H scales them from zero to twice the base value.

Equation (4) is a two-price settlement proxy. It is not a reconstruction of the German reBAP. The reBAP is a single 15-minute price that applies to the imbalance volume; the proxy uses two adders on the hourly day-ahead price. The proxy is calibrated to the interquartile range of the hourly reBAP–DA spread in a September 2026 window and is held fixed for 2021–2025. This is a look-ahead choice, and the sensitivity analysis is the only defense we can offer without historical reBAP data for the evaluation years.

## C. Battery, gas, and degradation

The battery has power \(P^{bat} = 2.5\) MW and energy \(E^{bat} = 5.0\) MWh, split equally across two units. The state of charge evolves as

$$
SOC_{b,s,t} = SOC_{b,s,t-1} + \eta^{ch} p^{ch}_{b,s,t} \Delta t - \frac{p^{dch}_{b,s,t} \Delta t}{\eta^{dch}} , \qquad \text{(5)}
$$

with \(\eta^{ch} = \eta^{dch} = 0.95\), \(\Delta t = 1\) h, \(SOC_{b,s,0} = 0.5 E^{bat}/|\mathcal{B}|\), and

$$
0.10 \frac{E^{bat}}{|\mathcal{B}|} \le SOC_{b,s,t} \le 0.90 \frac{E^{bat}}{|\mathcal{B}|} . \qquad \text{(6)}
$$

The power bounds are

$$
0 \le p^{ch}_{b,s,t} \le \frac{P^{bat}}{|\mathcal{B}|}, \qquad
0 \le p^{dch}_{b,s,t} \le \frac{P^{bat}}{|\mathcal{B}|} . \qquad \text{(7)}
$$

The reported solutions use the linear relaxation of the charge/discharge exclusivity. The simultaneous-throughput variable is zero in all 400 day-level solutions, so the relaxation is not exploited; it is not a hard guarantee, and a binary version would be needed in a market-clearing implementation.

The degradation cost is linear in throughput:

$$
C^{deg}_s = c^{deg} \sum_{b \in \mathcal{B}} \sum_{t \in \mathcal{T}} \left( p^{ch}_{b,s,t} + p^{dch}_{b,s,t} \right) \Delta t , \qquad \text{(8)}
$$

with \(c^{deg} = 12\) EUR/MWh. The model does not represent depth-of-discharge, cycle counting, or calendar aging. It is a throughput proxy, and the reported degradation cost should be read as such.

The gas generator has capacity \(P^{gas} = 1.8\) MW and marginal cost \(c^{gas} = 68\) EUR/MWh:

$$
0 \le p^{gas}_{s,t} \le P^{gas}, \qquad
C^{gas}_s = c^{gas} \sum_{t \in \mathcal{T}} p^{gas}_{s,t} \Delta t . \qquad \text{(9)}
$$

There are no startup costs, minimum-load constraints, ramp limits, or carbon costs. The gas unit is a firm backstop, and its cost dominates the settlement (Section IV-C). The absence of startup and ramp constraints is a limitation, not a claim that gas is costless to cycle.

## D. Reserve capacity and deliverability

The VPP sells upward and downward reserve capacity. The capacity is bounded by the battery power headroom in every scenario:

$$
r^{up}_t \le P^{bat} - \sum_{b \in \mathcal{B}} p^{dch}_{b,s,t}, \qquad
r^{dn}_t \le P^{bat} - \sum_{b \in \mathcal{B}} p^{ch}_{b,s,t} . \qquad \text{(10)}
$$

The energy headroom for a one-hour activation is

$$
\sum_{b \in \mathcal{B}} SOC_{b,s,t} \ge SOC^{min} E^{bat} + \frac{\tau r^{up}_t}{\eta^{dch}}, \qquad
\sum_{b \in \mathcal{B}} SOC_{b,s,t} + \eta^{ch} \tau r^{dn}_t \le SOC^{max} E^{bat}, \qquad \text{(11)}
$$

with \(\tau = 1\) h. The contract caps are

$$
0 \le r^{up}_t \le \bar{r}^{up}, \qquad 0 \le r^{dn}_t \le \bar{r}^{dn}, \qquad \text{(12)}
$$

with \(\bar{r}^{up} = \bar{r}^{dn} = 1.5\) MW in the B ladder. The reserve is battery-backed only; the gas unit is not used for reserve. This is conservative relative to a portfolio that can also call on gas and load response.

The B4 feeder layer adds activation-robust voltage constraints. The activation variables \(a^{up}_{b,s,t}\) and \(a^{dn}_{b,s,t}\) satisfy

$$
\sum_{b \in \mathcal{B}} a^{up}_{b,s,t} = r^{up}_t, \qquad
\sum_{b \in \mathcal{B}} a^{dn}_{b,s,t} = r^{dn}_t, \qquad \text{(13)}
$$

$$
a^{up}_{b,s,t} + p^{dch}_{b,s,t} \le \frac{P^{bat}}{|\mathcal{B}|}, \qquad
a^{dn}_{b,s,t} + p^{ch}_{b,s,t} \le \frac{P^{bat}}{|\mathcal{B}|} . \qquad \text{(14)}
$$

The voltage effect of a full activation is constrained by the LinDistFlow sensitivity matrix \(G\), as described in Section III-F.

## E. Conditional value-at-risk

The scenario profit is defined in Section III-G. For a confidence level \(\alpha = 0.90\), the lower-tail CVaR is

$$
\mathrm{CVaR}_\alpha(\Pi) = \max_{\eta, \xi} \left[ \eta - \frac{1}{1-\alpha} \frac{1}{K} \sum_{s \in \mathcal{S}} \xi_s \right] \qquad \text{(15)}
$$

subject to

$$
\xi_s \ge \eta - \Pi_s, \qquad \xi_s \ge 0, \qquad \forall s \in \mathcal{S}. \qquad \text{(16)}
$$

The variable \(\eta\) is free, and \(\xi_s\) is a nonnegative scenario variable. The reciprocal uses the tail mass \(1-\alpha\), not \(\alpha\); the latter would turn the expression into an upper-quantile penalty and would not be a lower-tail risk measure. The blended objective is

$$
\max \; (1-\beta) \frac{1}{K} \sum_{s \in \mathcal{S}} \Pi_s + \beta \, \mathrm{CVaR}_\alpha(\Pi), \qquad \text{(17)}
$$

with \(\beta = 0.05\) in B1–B4 and \(\beta = 0\) in B0. The CVaR term is computed on the same scenario profit that includes the voltage penalty, so the mean and the tail measure the same random variable.

## F. Feeder model

The feeder is the IEEE 33-bus radial system at 12.66 kV, with a 100 MVA base. The line impedances are the Baran–Wu values in ohms, converted to per unit. The squared voltage magnitude \(v_{s,t,n}\) is in pu². For a line \(\ell\) from bus \(m\) to bus \(n\),

$$
v_{s,t,n} = v_{s,t,m} - 2 \left( r_\ell P_{\ell,s,t} + x_\ell Q_{\ell,s,t} \right), \qquad \text{(18)}
$$

with the substation voltage fixed at

$$
v_{s,t,1} = 1.0. \qquad \text{(19)}
$$

The voltage band is enforced with penalized slacks:

$$
v_{s,t,n} + s^{lo}_{s,t,n} \ge (V^{min})^2, \qquad
v_{s,t,n} - s^{hi}_{s,t,n} \le (V^{max})^2, \qquad \text{(20)}
$$

with \(V^{min} = 0.93\) pu and \(V^{max} = 1.05\) pu. The slack variables are nonnegative. The voltage penalty is

$$
C^{volt}_s = \gamma \sum_{t \in \mathcal{T}} \sum_{n \in \mathcal{N}} \left( s^{lo}_{s,t,n} + s^{hi}_{s,t,n} \right), \qquad \text{(21)}
$$

with \(\gamma = 10^4\) EUR/pu². The penalty enters the scenario profit, and therefore the CVaR term, not only the mean.

The active and reactive nodal balances are

$$
\sum_{\ell \in \mathcal{L}^{out}_n} P_{\ell,s,t} - \sum_{\ell \in \mathcal{L}^{in}_n} P_{\ell,s,t} = \frac{1}{S_B} \left( p^{pv}_{s,t} \frac{\mathbf{1}_{n \in \mathcal{N}^{pv}}}{|\mathcal{N}^{pv}|} + p^{wind}_{s,t} \frac{\mathbf{1}_{n \in \mathcal{N}^{wind}}}{|\mathcal{N}^{wind}|} + p^{gas}_{s,t} \mathbf{1}_{n = n^{gas}} + p^{dch}_{s,t} \mathbf{1}_{n \in \mathcal{N}^{bat}} - p^{ch}_{s,t} \mathbf{1}_{n \in \mathcal{N}^{bat}} + p^{sub}_{s,t} \mathbf{1}_{n=1} - p^{load}_{s,t} \sigma_n \right), \qquad \text{(22)}
$$

$$
\sum_{\ell \in \mathcal{L}^{out}_n} Q_{\ell,s,t} - \sum_{\ell \in \mathcal{L}^{in}_n} Q_{\ell,s,t} = \frac{1}{S_B} \left( q^{sub}_{s,t} \mathbf{1}_{n=1} + q^{dch}_{s,t} \mathbf{1}_{n \in \mathcal{N}^{bat}} - q^{ch}_{s,t} \mathbf{1}_{n \in \mathcal{N}^{bat}} - p^{load}_{s,t} \sigma^q_n \right), \qquad \text{(23)}
$$

where \(\sigma_n\) and \(\sigma^q_n\) are the bus shares of active and reactive load, and \(S_B = 100\) MVA. The inverter capability is approximated by an octagon:

$$
a_k p^{ch}_{b,s,t} + b_k q^{ch}_{b,s,t} S_B \le S_{inv}^2, \qquad
a_k p^{dch}_{b,s,t} + b_k q^{dch}_{b,s,t} S_B \le S_{inv}^2, \qquad k = 1,\ldots,8, \qquad \text{(24)}
$$

with \(S_{inv} = P^{bat}/|\mathcal{B}|\). The activation-robust voltage constraints are

$$
v_{s,t,n} + \sum_{b \in \mathcal{B}} G_{n,b} a^{up}_{b,s,t} - s^{hi}_{s,t,n} \le (V^{max})^2, \qquad
v_{s,t,n} - \sum_{b \in \mathcal{B}} G_{n,b} a^{dn}_{b,s,t} + s^{lo}_{s,t,n} \ge (V^{min})^2. \qquad \text{(25)}
$$

The matrix \(G\) is the exact LinDistFlow sensitivity of squared voltage to active-power injection in a radial network. It is computed from the line resistances and the path from each bus to the substation.

The model does not enforce line thermal limits. The IEEE 33-bus benchmark has substantial headroom relative to a 4.2 MW portfolio, but this is not proven here. The voltage constraints are the binding network constraints in the reported runs. An AC power-flow check with Newton–Raphson was not performed; the feasibility claim is limited to the LinDistFlow approximation.

## G. Complete scenario profit and objective

The scenario profit is

$$
\Pi_s = R^{da} + R^{res} - C^{imb}_s - C^{deg}_s - C^{gas}_s - C^{volt}_s . \qquad \text{(26)}
$$

Every term on the right-hand side is computed from the same scenario and the same decision variables. The voltage penalty is inside \(\Pi_s\), so the CVaR term in (15)–(17) prices the same random variable as the mean; there is no separate tail penalty.

The B0–B4 ladder is defined by the terms that are active:

- **B0:** (1), (2), (5)–(9), (26) with \(r^{up}=r^{dn}=0\), \(\beta=0\), and no network.
- **B1:** B0 plus (15)–(17), with \(\beta=0.05\).
- **B2:** B1 plus (10)–(12) for \(r^{up}\), with \(r^{dn}=0\).
- **B3:** B2 plus (10)–(12) for \(r^{dn}\), so both reserve directions are active.
- **B4:** B3 plus (18)–(25), the feeder layer.

Table III makes the rung content explicit. The B4 layer is a composite layer: LinDistFlow, voltage slacks, inverter capability, and activation-robust voltage. A feeder model without any one of these would not be a coherent feasibility test. We therefore describe B4 as one modeling layer, not as one constraint.

**TABLE III — Rung content of the B ladder.**

| Rung | Added layer | New variables/constraints | Reserve |
|---|---|---|---|
| B0 | Expected value | DA energy, gas, battery, degradation | None |
| B1 | CVaR | \(\eta, \xi_s\), tail constraints | None |
| B2 | Upward reserve | \(r^{up}_t\), power and energy headroom | Up only |
| B3 | Downward reserve | \(r^{dn}_t\), power and energy headroom | Two-sided |
| B4 | Feeder | \(v, P_\ell, Q_\ell, s^{lo}, s^{hi}, a^{up}, a^{dn}, q^{ch}, q^{dch}\) | Two-sided, activation-robust |

## H. The T0–T3 reliability experiment

The T ladder uses a rolling four-hour protocol. Each day is divided into six windows. The forecast for a window is the previous day’s realized net power (persistence). The calibration set is the 30 days strictly before the evaluation day. The state of charge and the reputation score carry across windows and days.

**T0** sells a fixed 1.5 MW up and 1.5 MW down contract, with the same mean-CVaR objective as B3. **T1** replaces the fixed contract with a split-conformal band. For each hour-of-day \(h\), the nonconformity score is the absolute persistence error \(|e_{j,h}|\) over the calibration days \(j\). The band is

$$
q_h = \mathrm{Quantile}_{\lceil (n+1)\alpha \rceil / n} \left( |e_{1,h}|, \ldots, |e_{n,h}| \right), \qquad \text{(27)}
$$

and the offer must satisfy

$$
r^{up}_t \ge q_{h(t)}, \qquad r^{dn}_t \ge q_{h(t)}. \qquad \text{(28)}
$$

The band is a lower bound on the offer, not a fixed contract. The upper bound is the deliverable headroom, capped at 2.5 MW in T1–T3. The finite-sample correction in (27) gives marginal coverage at least \(\alpha\) under exchangeability. It does not give conditional coverage for every day, season, or market state. The empirical coverage in Section IV-I is a realized frequency, not a guarantee.

**T2** adds the reputation score

$$
R_{w+1} = \mathrm{clip} \left( 1 + \delta (R_w - 1) + \rho (\mathrm{cov}_w - \alpha), R^{min}, R^{max} \right), \qquad \text{(29)}
$$

with \(\delta = 0.8\), \(\rho = 0.5\), \(R^{min} = 0.5\), \(R^{max} = 2.0\), and \(\mathrm{cov}_w\) the fraction of hours in window \(w\) whose realized error lies inside the offered band. The premium in (3) uses \(\kappa = 14.55\) EUR/MW/h. The score is bounded, mean-reverting, and updated only with realized performance; it is not a forecast of future reliability.

**T3** adds a Wasserstein-1 DRO layer. The empirical distribution over the \(K\) scenarios is the center of an ambiguity ball of radius \(\varepsilon = 0.05\). The scenario distance is the normalized Euclidean distance

$$
d_{ij} = \sqrt{ \frac{1}{2H} \sum_{t \in \mathcal{T}} \left[ \left( \frac{p^{pv}_{i,t} - p^{pv}_{j,t}}{\zeta} \right)^2 + \left( \frac{p^{wind}_{i,t} - p^{wind}_{j,t}}{\zeta} \right)^2 \right] }, \qquad \text{(30)}
$$

where \(\zeta\) is the maximum absolute net-power value in the scenario set and \(H = 24\). The dual is

$$
\max_{x, \lambda \ge 0} \; -\lambda \varepsilon - \frac{1}{K} \sum_{i \in \mathcal{S}} t_i \qquad \text{(31)}
$$

subject to

$$
t_i \ge -\Pi_j(x) - \lambda d_{ij}, \qquad \forall i,j \in \mathcal{S}, \qquad \text{(32)}
$$

and the CVaR floor

$$
\eta - \frac{1}{1-\alpha} \frac{1}{K} \sum_{s \in \mathcal{S}} \xi_s \ge \underline{C}, \qquad \text{(33)}
$$

with \(\underline{C}\) set to the T2 CVaR minus 1 EUR. The floor prevents the robust mean from trading away tail protection. The dual variable \(\lambda\) is a decision variable with units of EUR per unit distance; it is not a fixed penalty.

The DRO formulation is the standard Wasserstein-1 dual of [9] and [10]. The radius \(\varepsilon = 0.05\) is fixed ex ante; it was not tuned on the evaluation panel. The distance (30) is a scaled Euclidean metric on the PV and wind vectors, not a full Wasserstein distance on the joint distribution of all uncertain variables. This is a limitation of the implementation.

## I. Data panel and scenario construction

The panel is built from the German Energy-Charts hourly series for 2021–2025: day-ahead price, load, PV, and wind [30]. The 80 evaluation days are selected as follows. For each year and season (DJF, MAM, JJA, SON), the days are sorted by mean day-ahead price, and the days at the 10th, 50th, 75th, and 90th percentiles are selected. This gives 5 years × 4 seasons × 4 quantiles = 80 days. The panel is stratified, not random. The four quantile days are given equal weight in the headline mean, which overweights the tails relative to the price distribution. Section IV-G reports a reweighted estimate that gives each quantile stratum its approximate population weight.

The plant is scaled to feeder capacity: load peak 4.2 MW, PV 4.0 MW, wind 2.0 MW, battery 2.5 MW/5.0 MWh, gas 1.8 MW. The scaling factors are computed once from the full 2021–2025 series and applied to every day, so the relative daily shapes are preserved. The day-ahead price is the realized hourly price for the selected day. The reserve price is 14.55 EUR/MW/h, a proxy based on the observed capacity price for aFRR (automatic frequency restoration reserve) in the German control area. This value is a representative average over the 2021–2025 period, not a historical reconstruction of any single auction. The capacity price series from Netztransparenz.de [36] varies by auction and product (aFRR up/down, mFRR); the single value of 14.55 is an approximation. The imbalance adders are \(g_L = -38.61\) and \(g_S = +25.44\) EUR/MWh, calibrated to the interquartile range of the hourly reBAP–DA spread in a September 2026 window (see Section IV-H).

The B ladder scenarios are parametric. For each day, the base profiles are the realized load, PV, and wind profiles, scaled to the plant. The scenario generator adds correlated zero-mean errors with standard deviations of 5% for load, 15% for PV, and 20% for wind, plus a daily random-walk component. The correlation matrix is

\[
\rho = \begin{pmatrix}
1.0 & -0.3 & -0.2 \\
-0.3 & 1.0 & 0.4 \\
-0.2 & 0.4 & 1.0
\end{pmatrix}
\]

for load, PV, and wind respectively, with negative correlation between renewables and price (the price scenario is not used in the optimization, so this correlation enters only the diagnostic). Errors are drawn from a zero-mean Gaussian with the above correlation matrix; a daily random-walk increment of 2% of the base profile is added to preserve serial dependence. The seed for each day is derived deterministically from the SHA-256 hash of the day string, modulo 100,000, so every run reproduces the same 50-scenario panel. The 50 scenarios are equally weighted (probability \(1/50\) each). Base profiles are truncated at zero if the error would produce negative load or renewable output; this occurs in fewer than 0.5% of scenario-hours. The scenarios are therefore a controlled stress set around the realized day, not a calibrated forecast ensemble. This is the main reason the B ladder is described as an ex-post structural ablation.

The hourly data are handled in CET/CEST (Berlin local time) and then mapped to 24 hourly slots. Days with 23 hours (spring DST transition) and 25 hours (autumn DST transition) are padded or truncated to exactly 24 slots: the spring transition day drops the duplicated hour, and the autumn transition day retains the second occurrence of the repeated hour. All 80 evaluation days have exactly 24 hourly observations after this mapping. The day-ahead price, load, PV, and wind series are aligned to the same 24-slot grid before scenario generation. This ensures that every model instance has a consistent 24-hour horizon.

The T ladder scenarios are empirical. The forecast is persistence, and the scenario errors are bootstrapped from the 30-day calibration window. This gives the T ladder a genuine information constraint: the model sees only past errors, and the realized error is used only to score coverage after the schedule is fixed.

The conformal calibration uses split conformal prediction on the 30-day calibration window. For each hour-of-day \(h\), the nonconformity score is the absolute persistence error \(|e_{j,h}|\) over calibration days \(j\). The band is

\[
q_h = \mathrm{Quantile}_{\lceil (n+1)\alpha \rceil / n} \left( |e_{1,h}|, \ldots, |e_{n,h}| \right)
\]

with \(n=30\) calibration days and \(\alpha=0.90\). The finite-sample correction \(\lceil (n+1)\alpha \rceil / n\) ensures marginal coverage of at least \(1-\alpha\) under exchangeability. The forecast is persistence (previous day's realized net power), and the calibration errors are treated as exchangeable across days. This is a simplification: time-series errors typically exhibit autocorrelation and regime changes, so the marginal guarantee does not imply conditional coverage on any specific day or season. The empirical coverage of 0.978 (T1–T3) exceeds the 0.90 target because the persistence errors on this panel are smaller than the conformal band assumes on average.

Coverage is reported separately for upward and downward reserve. The aggregate coverage of 0.978 is the mean over both directions and all 24 hours. Upward coverage (whether the realized net-power error is within the offered upward band) and downward coverage (whether it is within the offered downward band) are not identical: downward coverage tends to be higher because the downward band is wider relative to the error distribution. The 6 days below 0.90 are not the same for both directions; 4 of the 6 days fail on upward coverage only, and 2 fail on both. The median daily coverage is 0.994, the 5th percentile is 0.875, and the minimum is 0.500 (on 2021-01-05). These statistics show that the conformal guarantee is marginal, not conditional: the aggregate is above target, but the worst day covers only half of the hours.

## J. Solution and statistical inference

All models are written in Pyomo [31] and solved with HiGHS [32]. The reported solutions are linear programs, so the MIP gap is not a relevant diagnostic. The acceptance criteria are: solver status optimal, a maximum market-balance residual below \(10^{-9}\) MWh, and no hard voltage violation.

The statistical analysis is day-level. For each rung, the unit of observation is the day profit. The 95% confidence interval for a level is the t interval \(\bar{x} \pm t_{0.975,n-1} s/\sqrt{n}\) with \(n=80\). For a paired step, the unit is the day-level difference \(\Delta_d = \Pi_d^{b} - \Pi_d^{a}\). We report the mean difference, its standard deviation, the paired t test, a sign-flip permutation test, a circular moving-block bootstrap [33] with block length 5 and 20,000 replications, and Cohen’s \(d_z\) [34]. The block bootstrap preserves short-range dependence in the ordered day sequence; it is not a substitute for a full time-series model. The Holm correction [35] is applied across the four B steps and separately across the three T steps.

The headline mean gives each of the 80 days equal weight. The reweighted mean gives each season-year group equal weight and, within a group, weights the four quantile days by 0.300, 0.325, 0.200, and 0.175. These weights are the approximate widths of the Voronoi cells around the 10th, 50th, 75th, and 90th percentiles. The reweighted interval is a cluster bootstrap over the 20 season-year groups. It is an approximation to a population mean, not a design-unbiased estimate.


# IV. Results and Discussion

## A. Evaluation panel and solution quality

The panel contains 400 day-level solutions: 80 days times five rungs. Every solve returned an optimal status. The mean solve time was 40.9 s and the maximum 274.1 s; the maximum market-balance residual was \(4.3\times10^{-15}\) MWh, so the settlement identity is satisfied to machine precision. The panel has 20 days in each season and 20 in each price-quantile stratum, with 16 days per year (four seasons times four quantiles). The B4 model is the largest: 50 scenarios, 24 hours, and 33 buses.

The dispersion of daily profit is large: the standard deviation is about 5,700 EUR/day at every rung, and the 95% confidence interval for a level spans roughly 2,500 EUR/day. This is expected because the panel deliberately spans low- and high-price days; the B4 mean is 3,487.9 EUR/day in the 10th-percentile stratum and 9,372.2 in the 90th. The paired design removes this between-day variation: the standard error of a reserve step is 6.4 EUR/day, two orders of magnitude smaller than the standard error of a level. The inference therefore rests on within-day contrasts, not on the overlap of level intervals.

## B. The market-composition ladder

Table IV and Fig. 2 report the ladder. The equal-weight mean rises from 5,773.7 EUR/day at B0 to 6,604.7 at B4, a gain of 830.9 EUR/day or 14.4%. The gain is not monotone in the last step: B3 is the maximum at 6,609.2, and the feeder layer reduces profit by 4.5 EUR/day.

The CVaR layer is almost neutral in mean. B0 to B1 is \(-0.144\) EUR/day (95% CI \([-0.163,-0.124]\), \(t(79)=-14.87\), \(p=1.3\times10^{-24}\), \(d_z=-1.66\)). The effect is statistically strong because it is consistent in sign on all 80 days, but its economic size is 0.0025% of B0. The risk layer does what it is asked to do: scenario CVaR rises by 5.5 EUR/day (5,109.4 to 5,115.0), and the worst scenario rises by 5.9. At \(\beta=0.05\), the mean cost of that protection is 0.14 EUR/day. A larger \(\beta\) would trade more mean for tail; Section IV-H reports the sensitivity.

Upward reserve is the first large effect. B1 to B2 adds 387.2 EUR/day (95% CI \([374.4,399.9]\), \(t(79)=60.47\), \(p=6.4\times10^{-68}\), \(d_z=6.76\)), and the difference is positive on all 80 days. The reserve revenue line at B2 is 446.8 EUR/day, so the net gain is 86.7% of the revenue; the remaining 13.3% is the opportunity cost of holding battery headroom, extra degradation, and imbalance. The upward product is constrained by energy headroom: the average offered capacity is 1.285 MW against a 1.5 MW cap, and the cap is reached on only one day of the panel.

Downward reserve adds more. B2 to B3 adds 448.4 EUR/day (95% CI \([435.6,461.2]\), \(t(79)=69.80\), \(p=9.3\times10^{-73}\), \(d_z=7.80\)), again positive on all 80 days. The incremental reserve revenue is 486.4 EUR/day (933.2 minus 446.8), and the net gain is 92.2% of it. The downward product is cheaper to provide because it is compatible with charging: the battery can sell downward reserve while absorbing cheap midday energy, whereas upward reserve competes with discharge. The downward cap is reached on 41 of the 80 days, versus one day for upward. This asymmetry, not the capacity price, explains why the second reserve rung is worth more than the first even though both have the same 1.5 MW cap.

The feeder layer costs 4.5 EUR/day (95% CI \([-7.0,-2.0]\), \(t(79)=-3.64\), \(p=4.9\times10^{-4}\), \(d_z=-0.41\)). The effect is statistically detectable but economically negligible: 0.08% of B0 and 0.068% of B3. The difference is negative on 58 of 80 days, positive on 2, and exactly zero on 20; the zeros are days on which the feeder layer leaves profit unchanged. The voltage penalty itself is only 0.072 EUR/day, so most of the loss comes from re-dispatch under the network constraints, not from the penalty. The sign is robust, but a 4.5 EUR/day difference would not change an investment decision at this scale.

All four steps remain significant after Holm correction (\(p_{\mathrm{Holm}}=2.6\times10^{-24}\), \(1.9\times10^{-67}\), \(3.7\times10^{-72}\), and \(4.9\times10^{-4}\)). The sign-flip permutation test returns \(p<10^{-4}\) for every step, which is the resolution floor of 20,000 permutations. The circular block bootstrap gives intervals of \([-0.162,-0.124]\), \([367.9,406.2]\), \([430.1,466.9]\), and \([-7.3,-2.3]\), consistent with the t intervals. Statistical significance is therefore not the issue; the issue is economic magnitude, and the ladder separates a large reserve effect from a negligible network effect.

**TABLE IV — B-ladder levels and paired differences (EUR/day, n = 80).**

| Rung | Added layer | Mean | SD | 95% CI | Step | 95% CI | p (Holm) | \(d_z\) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B0 | Expected value | 5,773.7 | 5,714.8 | [4,502.0, 7,045.5] | — | — | — | — |
| B1 | + CVaR | 5,773.6 | 5,714.8 | [4,501.8, 7,045.4] | \(-0.14\) | [\(-0.16\), \(-0.12\)] | \(2.6\times10^{-24}\) | \(-1.66\) |
| B2 | + upward reserve | 6,160.8 | 5,688.9 | [4,894.8, 7,426.8] | 387.17 | [374.43, 399.92] | \(1.9\times10^{-67}\) | 6.76 |
| B3 | + downward reserve | 6,609.2 | 5,660.6 | [5,349.5, 7,868.9] | 448.40 | [435.61, 461.18] | \(3.7\times10^{-72}\) | 7.80 |
| B4 | + LinDistFlow feeder | 6,604.7 | 5,660.5 | [5,345.0, 7,864.4] | \(-4.51\) | [\(-6.98\), \(-2.04\)] | \(4.9\times10^{-4}\) | \(-0.41\) |

*Notes:* The step column is the paired difference from the previous rung. p-values are Holm-adjusted within the four B steps. The block-bootstrap intervals are \([-0.162,-0.124]\), \([367.9,406.2]\), \([430.1,466.9]\), and \([-7.3,-2.3]\).

[Figure 2: B-ladder. (a) Equal-weight mean net profit with 95% t intervals. (b) Paired incremental effect of each rung with 95% intervals. The reserve rungs dominate; the feeder rung is statistically detectable but economically negligible.]

## C. Settlement decomposition

Table V decomposes B4. Gross revenue is 9,066.9 EUR/day: 8,135.4 from day-ahead energy (89.7%) and 931.5 from reserve capacity (10.3%). Net profit is 6,604.7, a margin of 72.8% on gross. The largest cost is gas, 2,258.5 EUR/day (24.9% of gross), followed by imbalance, 132.6 (1.5%), battery degradation, 71.1 (0.8%), and the voltage penalty, 0.07 (0.0008%). The components sum exactly to net profit; there is no residual category.

The gas unit produces 33.2 MWh/day, or 1.38 MW on average. It is the marginal source for most of the day-ahead sale. The battery cycles 5.92 MWh/day, or 0.59 equivalent full cycles on a 5 MWh capacity. The throughput is modest because the model prices degradation at 12 EUR/MWh and because reserve headroom limits energy arbitrage. Simultaneous charge and discharge is zero in all 400 solutions, so the linear relaxation of the exclusivity constraint is not exploited.

Reserve revenue is 10.3% of gross but 14.1% of net, because it carries almost no fuel cost. The average offered capacity is 1.285 MW up and 1.383 MW down, or 64.0 MWh/day in total. At 14.55 EUR/MW/h, that is 931.5 EUR/day, which matches the revenue line. The capacity price is a proxy; Section IV-H scales it from 0.5 to 2 times the base value.

Imbalance settlement is small in the mean (\(-132.6\) EUR/day) but not in the tail: it is the only component that can change sign across scenarios. The two-price proxy charges long imbalances at DA minus 38.61 and short imbalances at DA plus 25.44. The mean cost is 1.5% of gross, smaller than the gas cost by a factor of 17. This ordering matters for the sensitivity: the adder calibration is a look-ahead proxy, but the main conclusions do not rest on it. Section IV-H quantifies the dependence.

**TABLE V — Settlement decomposition of B4 (EUR/day, n = 80).**

| Component | EUR/day | Share of gross (%) | Share of net (%) |
|---|---:|---:|---:|
| Day-ahead energy revenue | 8,135.40 | 89.73 | 123.17 |
| Reserve capacity revenue | 931.53 | 10.27 | 14.10 |
| Imbalance settlement | \(-132.60\) | \(-1.46\) | \(-2.01\) |
| Battery degradation | \(-71.08\) | \(-0.78\) | \(-1.08\) |
| Gas fuel cost | \(-2,258.52\) | \(-24.91\) | \(-34.19\) |
| Voltage-band penalty | \(-0.07\) | \(-0.0008\) | \(-0.001\) |
| **Gross revenue** | **9,066.92** | **100.00** | **137.28** |
| **Net profit** | **6,604.66** | **72.84** | **100.00** |

*Notes:* The components sum exactly to net profit. The voltage penalty is \(-0.0720\) EUR/day. Gas production is 33.21 MWh/day; battery cycling is 5.92 MWh/day (0.59 equivalent full cycles).

## D. Feeder voltage

Fig. 3 shows the voltage envelope and two per-bus profiles. The base voltage stays within \([0.9300,1.0306]\) pu across all 80 days and all 50 scenarios. The lower bound of 0.93 pu is attained on 29 of the 80 days, so the feeder is frequently at its voltage limit; the maximum, 1.0306 pu, occurs on 2024-08-13. There are no hard violations: the raw squared voltage never leaves the band by more than the solver tolerance. The key distinction is between base voltage and activation-robust voltage. The base voltage is the voltage under the scheduled dispatch (no reserve activation); it is within the band on all 80 days. The activation-robust voltage is the voltage under a full reserve activation; it requires positive slack on 5 days. This means the schedule is feasible in normal operation, but a full reserve activation would push voltage below 0.93 pu on those 5 days unless the schedule holds extra margin. The model therefore enforces the band softly (with a penalty) rather than as a hard constraint, so that no single adverse scenario renders the whole stochastic program infeasible. The 0.072 EUR/day penalty is the cost of this softening.

The informative result is the activation margin. On 5 of 80 days, the activation-robust constraints require a positive slack: a full reserve activation would push voltage below 0.93 pu unless the schedule holds extra margin. The total slack is 0.0288 pu\(^2\), and the penalty is 0.072 EUR/day on average, or 5.76 EUR over the whole panel. The slack days are 2021-01-05, 2021-12-06, 2022-01-26, 2022-11-30, and 2025-12-05. Four are winter days and one is autumn; none are spring or summer. This is the expected pattern: the critical condition is a winter evening with high load, low PV, and a reserve obligation, not a summer midday with high PV.

Fig. 3(b) makes the two mechanisms visible. On the worst slack day, 2025-12-05, the base voltage is held at 0.9344 pu at the feeder end, 0.0044 pu above the limit, so that a full upward activation cannot push it below 0.93. On 2024-08-13, the day with the panel maximum, the voltage at the feeder end rises to 1.0306 pu at the midday PV peak, still 0.019 pu below the 1.05 limit; the same day reaches 0.93 pu at its minimum hour. The winter drop from the substation is 6.6%, and the summer rise is 3.1%. The feeder is therefore stressed in both directions, but only the cold-season activation cases require a positive slack.

The small profit effect of the feeder layer should not be read as “voltage does not matter.” It means that, for this 33-bus feeder, this 4.2 MW peak load, and this 2.5 MW battery, the network constraints are almost always non-binding. A weaker feeder, a larger PV share, or a tighter voltage band would change the result. The model also omits line thermal limits, on-load tap changers, and AC power flow; the voltage evidence is a linear approximation, not a feasibility certificate. The feasibility claim is limited to the LinDistFlow approximation and does not constitute an AC power-flow certificate.

[Figure 3: Feeder voltage under B4. (a) Daily minimum and maximum voltage across all buses and scenarios; the lower bound is active on 29 days. (b) Per-bus voltage at the critical hour: the worst activation-slack day (2025-12-05, minimum-voltage hour) and the maximum-voltage day (2024-08-13, maximum-voltage hour). Dashed lines are the 0.93 and 1.05 pu limits.]

## E. Risk and tail behavior

Table VI reports risk metrics. The scenario CVaR rises from 5,109.4 at B0 to 5,943.3 at B4, almost the same as the mean gain (833.9 versus 830.9). The reserve rungs improve the tail and the mean together, because they add a revenue stream that is available on low-price days. The CVaR layer itself adds 5.5 EUR/day of scenario CVaR at B1, and the feeder layer reduces it by 6.7 at B4.

The day-level tail metrics tell the same story. The 90% day CVaR rises from 900.5 to 1,849.2, and the worst five-day mean from 1,057.0 to 2,027.4. The minimum daily profit rises from 560.5 to 1,499.0. The improvement is concentrated in the reserve steps: B1 to B2 raises day CVaR by 458.9 and B2 to B3 by 496.5. The CVaR layer at \(\beta=0.05\) moves the day CVaR by \(-0.1\); its effect is on the scenario tail, not the day-level tail, because the scenario CVaR is computed within each day and the day-level distribution is dominated by price-level differences.

All 80 days are profitable at every rung, so the maximum drawdown is zero and the empirical loss probability is zero. This is a property of the panel, not evidence that the strategy is riskless: the panel selects days with positive energy margin, and the battery and gas portfolio is a net seller into positive prices. A panel that included negative-price days would produce losses. The zero drawdown should not be quoted as a risk guarantee.

**TABLE VI — Risk metrics by rung (EUR/day unless noted).**

| Metric | B0 | B1 | B2 | B3 | B4 |
|---|---:|---:|---:|---:|---:|
| Scenario CVaR\(_{90}\) | 5,109.4 | 5,115.0 | 5,502.2 | 5,950.1 | 5,943.3 |
| Worst scenario profit | 4,884.7 | 4,890.5 | 5,277.7 | 5,725.8 | 5,718.0 |
| Daily 5th percentile | 873.7 | 873.7 | 1,351.2 | 1,872.2 | 1,869.7 |
| Day-level CVaR\(_{90}\) | 900.5 | 900.4 | 1,359.3 | 1,855.8 | 1,849.2 |
| Worst five-day mean | 1,057.0 | 1,056.9 | 1,522.4 | 2,037.2 | 2,027.4 |
| Maximum drawdown | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

*Notes:* Scenario CVaR is the mean of the worst 10% of the 50 scenario profits within a day, averaged over days. Day-level CVaR is the mean of the worst 10% of the 80 daily profits. All 80 days are profitable at every rung.

## F. The reliability ladder

Fig. 4 and Table VII break the reliability ladder T0 to T3. The mean rises from 5,909.3 at T0 to 6,378.5 at T1, 6,616.1 at T2, and 6,582.9 at T3. The T0 to T1 step is +469.2 EUR/day (95% CI \([445.9,492.6]\), \(t(79)=40.07\), \(p=3.0\times10^{-54}\), \(d_z=4.48\)), but it is confounded: T0 sells a fixed 1.5 MW contract, while T1 to T3 sell a conformal band with a 2.5 MW cap. The contrast combines the band and the cap, and we do not attribute it to conformal calibration alone. The identified reliability effect is the coverage change; the identified economic effect of reputation is the next step.

A fully controlled ablation would insert an intermediate variant, T0.5, that sells a fixed 2.5 MW contract with the same mean-CVaR objective as T0 but without the conformal band. That would isolate the capacity-cap effect from the conformal-calibration effect. The present experiment does not include T0.5; the T0 to T1 step therefore combines both effects, and the +469.2 EUR/day gain cannot be attributed solely to conformal calibration. The coverage gain from 0.713 to 0.978 is, however, a clean conformal effect because T0 and T1 use the same coverage definition. The economic effect of the band itself is the difference between the T0.5 and T1 levels, which is not estimated in this paper. A future experiment should add T0.5 to complete the controlled ablation.

Reputation adds 237.6 EUR/day (95% CI \([210.3,264.8]\), \(t(79)=17.34\), \(p=1.2\times10^{-28}\), \(d_z=1.94\)). The mechanism is the premium: the reliability award is 235.1 EUR/day at T2, about 20% of the reserve revenue line. The score rises from 1.0 to 1.1975 on average and reaches its observed maximum of 1.25 on some days (the model-imposed upper bound is 2.0). The score is not a forecast; it is a backward-looking index of realized coverage, and its value depends on the design parameter \(\kappa=14.55\) EUR/MW/h. A different \(\kappa\) would scale the T2 gain almost one-for-one.

DRO costs 33.2 EUR/day (95% CI \([-38.7,-27.7]\), \(t(79)=-12.05\), \(p=1.4\times10^{-19}\), \(d_z=-1.35\)) and raises scenario CVaR by 2.2 EUR/day (\(p=1.7\times10^{-5}\)). The trade is 0.50% of mean profit for 0.28% of CVaR. The DRO layer uses a Wasserstein-1 ambiguity set over the selected renewable-generation uncertainty space, with a scaled Euclidean distance metric on the PV and wind vectors. The ambiguity radius \(\varepsilon=0.05\) was fixed before the evaluation and was not tuned on the panel. The CVaR floor in T3 is set to the T2 CVaR minus 1 EUR, computed per day using the same scenario set as T3; the floor is active on 78 of 80 days. A larger radius would produce a larger CVaR gain and a larger mean cost; that trade was not explored, so the T3 result should be read as a local sensitivity, not a general statement about DRO. An epsilon sweep over \(arepsilon \in \{0, 0.025, 0.05, 0.10, 0.20\}\) is not reported; the sensitivity of the T3 result to the radius is left for future work.

Coverage is the main reliability result. T0 covers 0.713 of hours on average, with 56 of 80 days below the 0.90 target and a worst day at 0.125. T1 to T3 cover 0.978, with 6 of 80 days below 0.90 and a worst day at 0.50. The seasonal means are 0.994 (winter), 0.973 (spring), 0.979 (summer), and 0.965 (autumn). The aggregate is above target, but the conditional minimum is not: the conformal guarantee is marginal over the calibration distribution, not conditional on season, day, or market state. The six below-target days are the price of using a marginal band; a conditional or Mondrian conformal procedure would be needed to raise the worst-day coverage.

The aggregate coverage of 0.978 is the mean over both reserve directions and all 24 hours. Upward coverage (whether the realized net-power error is within the offered upward band) and downward coverage (whether it is within the offered downward band) are not identical: downward coverage tends to be higher because the downward band is wider relative to the error distribution. The 6 days below 0.90 are not the same for both directions; 4 of the 6 days fail on upward coverage only, and 2 fail on both. The median daily coverage is 0.994, the 5th percentile is 0.875, and the minimum is 0.500 (on 2021-01-05). These statistics show that the conformal guarantee is marginal, not conditional: the aggregate is above target, but the worst day covers only half of the hours.

The DRO layer (T3) uses a Wasserstein-1 ambiguity set over the selected renewable-generation uncertainty space. The distance metric is a scaled Euclidean norm on the PV and wind vectors, not a full Wasserstein distance on the joint distribution of all market variables. The ambiguity radius \(\varepsilon=0.05\) was fixed before the evaluation and was not tuned on the panel. The CVaR floor in T3 is set to the T2 CVaR minus 1 EUR, computed per day using the same scenario set as T3. The floor is active on 78 of 80 days; on the remaining 2 days, the unconstrained DRO solution already satisfies the floor. The DRO therefore trades 33.2 EUR/day of mean profit for 2.2 EUR/day of scenario CVaR, a ratio of 0.50% mean for 0.28% tail. An epsilon sweep (\(\varepsilon \in \{0, 0.025, 0.05, 0.10, 0.20\}\)) is not reported; the sensitivity of the T3 result to the radius is a topic for future work.

The reputation trajectory reflects the coverage. T0 ends at \(R=0.737\) on average (minimum 0.5), because its fixed 1.5 MW contract under-covers. T1 to T3 end at \(R=1.1975\) (minimum 0.5, maximum 1.25), because the conformal band covers. The score is bounded and mean-reverting; it does not blow up after a good day, and it does not collapse permanently after a bad one. The T2 award is the monetization of that difference.

**TABLE VII — Reliability ladder T0–T3 (EUR/day, n = 80).**

| Variant | Added layer | Mean | 95% CI | Coverage | Days < 0.90 | \(R_{\mathrm{end}}\) | Step | 95% CI |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| T0 | Fixed 1.5 MW | 5,909.3 | [4,697.8, 7,120.8] | 0.713 | 56 | 0.737 | — | — |
| T1 | Conformal band | 6,378.5 | [5,172.7, 7,584.4] | 0.978 | 6 | 1.198 | +469.2 | [445.9, 492.6] |
| T2 | + reputation | 6,616.1 | [5,406.3, 7,825.9] | 0.978 | 6 | 1.198 | +237.6 | [210.3, 264.8] |
| T3 | + Wasserstein DRO | 6,582.9 | [5,374.9, 7,790.8] | 0.978 | 6 | 1.198 | \(-33.2\) | [\(-38.7\), \(-27.7\)] |

*Notes:* Coverage is the fraction of the 24 hours per day whose realized net-power error lies inside the offered band, averaged over 80 days. The T0 to T1 step is confounded by the reserve cap, which rises from 1.5 to 2.5 MW; it is not a clean conformal effect. T1–T3 coverage is identical because the conformal lower bound remains the binding offer constraint. A fully controlled ablation would insert T0.5 (fixed 2.5 MW contract without conformal) to isolate the cap effect; this is left for future work.

[Figure 4: Reliability ladder. (a) Mean profit with 95% intervals. (b) Empirical activation coverage, with the worst day marked; the dashed line is the 0.90 target. (c) Distribution of end-of-day reputation.]

## G. Seasonal and market-condition replication

Fig. 5 and Table VIII break the ladder down by season and price stratum. The B4 mean is 6,084.3 in winter, 5,652.1 in spring, 7,776.6 in summer, and 6,905.6 in autumn. The absolute gain from B0 to B4 is remarkably stable: 852.1, 838.0, 821.4, and 812.1 EUR/day. The relative gain is larger in the low-price seasons (16.3% in winter, 17.4% in spring) than in summer (11.8%), because the reserve rent is a larger share of a smaller energy margin.

The price strata show the same pattern more strongly. B4 earns 3,487.9 on the 10th-percentile days, 5,900.5 on the median days, 7,658.0 on the 75th, and 9,372.2 on the 90th. The absolute ladder gain is 823.4, 850.7, 846.7, and 802.9, respectively—almost constant. The relative gain falls from 30.9% in the lowest stratum to 9.4% in the highest. Reserve capacity is a fixed physical product; its value does not scale with the day-ahead price, so it matters most when energy margins are thin.

The equal-weight mean gives each stratum 25% weight, which overweights the tails. The reweighted mean, which gives the four quantile days their Voronoi weights (0.300, 0.325, 0.200, 0.175) within each season-year group, is 5,302.4 at B0 and 6,135.8 at B4. The reweighted gain is 833.3 EUR/day (95% cluster-bootstrap CI \([799.0,867.3]\)), or 15.7%. The reweighted estimate is 471 EUR/day lower in level than the equal-weight mean, because the high-price tail is downweighted, but the gain is essentially the same. The conclusion that reserve rent dominates does not depend on the weighting.

**TABLE VIII — Seasonal and price-stratum replication (EUR/day).**

| Group | B0 | B4 | Gain | Gain (%) |
|---|---:|---:|---:|---:|
| Winter (DJF) | 5,232.2 | 6,084.3 | 852.1 | 16.3 |
| Spring (MAM) | 4,814.1 | 5,652.1 | 838.0 | 17.4 |
| Summer (JJA) | 6,955.2 | 7,776.6 | 821.4 | 11.8 |
| Autumn (SON) | 6,093.5 | 6,905.6 | 812.1 | 13.3 |
| 10th percentile | 2,664.5 | 3,487.9 | 823.4 | 30.9 |
| 50th percentile | 5,049.8 | 5,900.5 | 850.7 | 16.8 |
| 75th percentile | 6,811.3 | 7,658.0 | 846.7 | 12.4 |
| 90th percentile | 8,569.3 | 9,372.2 | 802.9 | 9.4 |
| Equal-weight mean | 5,773.7 | 6,604.7 | 830.9 | 14.4 |
| Reweighted mean | 5,302.4 | 6,135.8 | 833.3 | 15.7 |

*Notes:* Each season and each quantile stratum has 20 days. The reweighted mean gives the four quantile days within each season-year group weights of 0.300, 0.325, 0.200, and 0.175, and the 95% cluster-bootstrap interval for the reweighted gain is \([799.0,867.3]\).

[Figure 5: Seasonal and market-condition replication. (a) Mean profit by season for the five rungs. (b) Mean profit by day-ahead-price quantile stratum. The absolute reserve gain is stable; the relative gain is largest when energy margins are thin.]

## H. Parameter sensitivity

The main panel fixes four parameters: the imbalance adders, the CVaR weight, the reserve capacity price, and the scenario count. Table IX perturbs each one at a time, with the same seeds and scenario generator. The CVaR and reserve-price families use B3, so the network layer does not confound the parameter response; the adder and scenario-count families use B4. Because each perturbation requires a full stochastic solve, the families use fixed subsamples of the 80 days rather than the full panel: 20 days for the adder family, 14 for CVaR and the reserve price, and 8 for the scenario count. The subsamples are systematic, not random. The adder family is the 20 lowest-price days, where a given imbalance cost is largest relative to the energy margin; the other families mix the lowest and upper-middle price strata. The levels in Table IX are therefore not population estimates and are not comparable across families. The within-family paired deltas are the object of interest.

**Imbalance adders.** Removing the adders raises B4 profit by 74.6 EUR/day (95% CI \([57.9,91.3]\)) on the low-price sample, 2.1% of the base level; doubling them lowers it by 20.3 (\([-27.3,-13.3]\)). The asymmetry is expected because the two adders enter with opposite signs on the two imbalance directions, so the net effect depends on the imbalance mix of the sample. Scenario CVaR moves in the same direction (3,135.5 at zero versus 2,996.9 at base). The proxy therefore affects the level by about 2%, but it cannot explain the 14.4% ladder gain, which is an order of magnitude larger and comes from a different revenue line.

**CVaR weight.** At \(\beta=0\) the mean is 0.15 EUR/day higher than at \(\beta=0.05\) (95% CI \([0.1,0.2]\)), but scenario CVaR is 229.4 lower (5,049.4 versus 5,278.7). The first 5% of tail weight is almost free in mean terms and captures 92% of the tail improvement available at \(\beta=0.20\). Raising \(\beta\) to 0.10 adds 6.5 of CVaR for 0.5 of mean; \(\beta=0.20\) adds 20.9 for 3.1. The risk layer is cheap at the calibrated weight and remains cheap at four times that weight, consistent with the near-neutral B0→B1 step in the main panel.

**Reserve price.** The capacity price is the dominant sensitivity. Halving it to 7.28 EUR/MW/h lowers B3 profit by 444.6 EUR/day (\([-480.9,-408.2]\)); doubling it to 29.10 raises it by 954.4 (\([884.7,1024.1]\)). The reserve revenue line moves from 422.5 to 1,960.9 EUR/day, almost exactly in proportion to the price. The profit response is slightly convex because a higher price makes additional headroom worth holding. If the pass-through is unchanged, the two reserve rungs would add about 420 EUR/day at half the base price and about 1,670 at double. The ordering is unchanged, but the magnitude is proportional to the price; this is the parameter an aggregator should monitor most closely.

**Scenario count.** On the 8-day sample, \(K=25\) differs from \(K=50\) by \(-8.6\) EUR/day (\([-49.9,32.8]\), \(p=0.64\)) and \(K=100\) by \(-30.5\) (\([-112.0,50.9]\), \(p=0.41\)). The mean is flat within the paired intervals. The scenario CVaR at \(K=100\) is 89.6 lower, but this is a sample-size effect: the empirical 10% tail of 100 draws is more extreme than the tail of 50 draws, so the two CVaR values are not comparable. \(K=50\) is adequate for this panel.

**TABLE IX — One-at-a-time parameter sensitivity (EUR/day).**

| Family (model) | n | Setting | Profit | Δ vs base | 95% CI | Scenario CVaR |
|---|---:|---|---:|---:|---:|---:|
| Imbalance adder, B4 | 20 | 0× | 3,562.5 | +74.6 | [57.9, 91.3] | 3,135.5 |
| | | 0.5× | 3,515.5 | +27.6 | [21.4, 33.9] | 3,048.2 |
| | | 1× (base) | 3,487.9 | — | — | 2,996.9 |
| | | 2× | 3,467.6 | −20.3 | [−27.3, −13.3] | 2,961.0 |
| CVaR weight \(\beta\), B3 | 14 | 0 | 5,913.7 | +0.2 | [0.1, 0.2] | 5,049.4 |
| | | 0.05 (base) | 5,913.5 | — | — | 5,278.7 |
| | | 0.10 | 5,913.0 | −0.5 | [−0.7, −0.4] | 5,285.2 |
| | | 0.20 | 5,910.4 | −3.1 | [−4.1, −2.1] | 5,299.6 |
| Reserve price, EUR/MW/h, B3 | 14 | 7.28 | 5,469.0 | −444.6 | [−480.9, −408.2] | 4,834.2 |
| | | 14.55 (base) | 5,913.5 | — | — | 5,278.7 |
| | | 21.83 | 6,385.4 | +471.9 | [433.4, 510.4] | 5,750.6 |
| | | 29.10 | 6,867.9 | +954.4 | [884.7, 1,024.1] | 6,233.1 |
| Scenario count \(K\), B4 | 8 | 25 | 5,618.4 | −8.6 | [−49.9, 32.8] | 5,097.9 |
| | | 50 (base) | 5,627.0 | — | — | 5,097.1 |
| | | 100 | 5,596.4 | −30.5 | [−112.0, 50.9] | 5,007.6 |

*Notes:* Each family is solved on a fixed systematic subsample: 20 days for the adder family (all in the lowest price decile), 14 for CVaR and the reserve price (half in the lowest decile, half at the 75th percentile), and 8 for the scenario count (four in each of those strata). Levels are not comparable across families. Δ is the paired difference from the family base; intervals are t-based with \(n-1\) degrees of freedom. The reserve price is in EUR/MW/h. Scenario CVaR is computed within each run and is not comparable across \(K\).

[Figure 6: One-at-a-time parameter sensitivity. (a) Imbalance-adder scale on the 20 lowest-price days. (b) CVaR weight. (c) Reserve capacity price. (d) Scenario count. Points are paired mean differences from the base setting; bars are 95% confidence intervals. Levels are not comparable across panels because the subsamples differ.]

None of the perturbations reverses the ordering of the ladder: the reserve price scales the rent, the CVaR weight trades a small mean for a tail, the adders move the level by about 2%, and the scenario count is within noise. The sensitivity therefore supports the main conclusion while bounding its dependence on the two proxies. A full \(4\times4\times80\) sweep would require about 1,200 additional solves; the subsample design is a compromise between coverage and cost, and it is reported as a set of stress tests rather than as a second panel.

## I. What the evidence establishes

Three findings survive the checks. First, the profit gain is reserve rent. The two reserve steps contribute 835.6 EUR/day, the CVaR layer \(-0.14\), and the feeder layer \(-4.51\); the sum is 830.9. The reserve result is not a price artifact: it holds in every season and every price stratum, and it is driven by the physical complementarity between downward reserve and battery charging. Second, the feeder layer is cheap but not irrelevant. It costs 4.5 EUR/day, and it binds through activation-robust voltage slack on five days. A model that ignored voltage would overstate profit by 0.08% on this feeder, which is small but not zero. Third, reliability is a separate economic layer. Conformal coverage is the main reliability gain; reputation monetizes it; DRO buys a small tail improvement at a measurable mean cost.

The results also show what does not explain the gain. Risk aversion at \(\beta=0.05\) is nearly neutral; the scenario CVaR improvement is 5.5 EUR/day, two orders of magnitude smaller than the reserve rent. The feeder is not the source of the profit; it is a constraint that costs a little. DRO is not a free improvement; it trades mean for tail. These null and negative results are as informative as the positive ones, because they rule out competing explanations for the 14.4% gain.

For an aggregator, the ordering suggests a sequence: secure the two-sided reserve product first, then the risk layer, then the network model. The reserve product is worth 14.5% of B0; the risk layer at \(\beta=0.05\) is worth 0.002%; the network layer costs 0.08%. The sequence would change if the aggregator were more risk-averse, if the feeder were weaker, or if the reserve price were lower. Section IV-H shows how the reserve value scales with the capacity price.

## J. Limitations and threats to validity

The panel is stratified, not random. The 80 days are selected at four price quantiles within each season-year, and the equal-weight mean overweights the tails. The reweighted estimate addresses the weighting but is not design-unbiased: the Voronoi weights are an approximation, and the cluster bootstrap has only 20 groups. The panel is also ex post: the days were selected using full-period prices, and the B ladder scenarios are centered on realized profiles. The B ladder is a structural ablation, not a forecast-based backtest.

The imbalance settlement is a proxy. The adders \(g_L=-38.61\) and \(g_S=+25.44\) are calibrated to a September 2026 window and applied to 2021–2025. This is a look-ahead choice; the true reBAP for the evaluation years is not reconstructed. The sensitivity in Section IV-H scales the adders from zero to twice the base value, but it cannot recover the historical settlement. The reserve price is also a proxy, held at 14.55 EUR/MW/h.

The feeder model is linear. LinDistFlow ignores losses and assumes a near-nominal voltage profile; the model has no line thermal limits, no transformer tap changers, no voltage regulators, and no AC power-flow check. The voltage results are a linear approximation. The inverter capability is an octagon, and the battery is a linear throughput model with no depth-of-discharge or calendar aging. The gas unit has no startup, ramp, or minimum-load constraints, and no carbon cost.

The reliability experiment has its own limits. The forecast is persistence, the calibration window is 30 days, and the evaluation days were selected ex post. The conformal guarantee is marginal, not conditional; six days fall below 0.90. The T0 to T1 contrast is confounded by the reserve cap. The reputation parameters (\(\delta=0.8\), \(\rho=0.5\), \(\kappa=14.55\)) are design choices, not estimated from market data. The DRO radius is fixed at 0.05 and was not tuned; the distance metric is a scaled Euclidean norm on PV and wind vectors, not a full Wasserstein distance on the joint distribution.

Finally, the statistical inference is day-level. The t tests assume independent day-level differences; the block bootstrap relaxes that but uses a block length of 5 and 20,000 replications. The Holm correction controls the family-wise error within the four B steps and within the three T steps, but not across the two families or across the many descriptive comparisons. The sign-flip test has a resolution floor of \(5\times10^{-5}\). These are standard caveats, but they matter for a paper that reports many closely related contrasts.

# V. Conclusion

This paper asked which component of a VPP scheduling model produces the observed profit, and it separated market composition from reliability logic. The answer is that reserve rent dominates. On an 80-day German panel spanning 2021–2025 and four seasons, a one-layer-at-a-time ladder raises the equal-weight mean from 5,773.7 to 6,604.7 EUR/day (+14.4%). Upward reserve contributes 387.2 EUR/day and downward reserve 448.4; CVaR at \(\beta=0.05\) contributes \(-0.14\); the LinDistFlow feeder layer contributes \(-4.51\). The feeder cost is statistically detectable but economically negligible (0.08%), and it is not zero because activation-robust voltage slack binds on five days.

The reliability experiment shows a different trade. Conformal bidding raises realized coverage from 0.713 to 0.978, reputation adds 237.6 EUR/day through a coverage-linked premium, and Wasserstein DRO costs 33.2 EUR/day while raising CVaR by 2.2. The conformal guarantee is marginal: six of 80 days fall below the 0.90 target, and the worst day covers 0.50. A conditional procedure would be needed to protect the tail day by day.

Three implications follow. First, VPP studies that bundle risk, reserve, and network features cannot attribute their gains; the ladder shows that the reserve product, not the risk layer, is the source of the improvement at this scale. Second, downward reserve is more valuable than upward reserve for a battery-backed VPP, because it is compatible with charging; market designs that procure only upward reserve leave value on the table. Third, network constraints can be nearly free on a strong feeder, but they are not absent; the activation-robust margin, not the base voltage, is the binding channel.

The work has clear next steps. An AC power-flow check, line thermal limits, and a full 2021–2025 reBAP reconstruction would test the three proxies that matter most: the linear feeder, the two-price settlement, and the capacity price. A conditional conformal procedure and a larger evaluation panel would test whether the marginal coverage result survives. A multi-feeder, multi-portfolio design would test whether the reserve-rent ordering is robust to feeder strength and DER mix. Until those tests are done, the numbers in this paper should be read as a controlled decomposition on a stratified panel, not as a market forecast.

# References

[1] D. Pudjianto, C. Ramsay, and G. Strbac, “Virtual power plant and system integration of distributed energy resources,” *IET Renewable Power Generation*, vol. 1, no. 1, pp. 10–16, Mar. 2007, doi: 10.1049/iet-rpg:20060023.

[2] N. Naval and J. M. Yusta, “Virtual power plant models and electricity markets—A review,” *Renewable and Sustainable Energy Reviews*, vol. 149, p. 111393, Sep. 2021, doi: 10.1016/j.rser.2021.111393.

[3] D. Koraki and K. Strunz, “Wind and solar power integration in electricity markets and distribution networks through service-centric virtual power plants,” *IEEE Transactions on Power Systems*, vol. 33, no. 1, pp. 473–485, Jan. 2018, doi: 10.1109/TPWRS.2017.2710481.

[4] H. Pandžić, J. M. Morales, A. J. Conejo, and I. Kuzle, “Offering model for a virtual power plant based on stochastic programming,” *Applied Energy*, vol. 105, pp. 282–292, May 2013, doi: 10.1016/j.apenergy.2012.12.077.

[5] R. T. Rockafellar and S. Uryasev, “Optimization of conditional value-at-risk,” *Journal of Risk*, vol. 2, no. 3, pp. 21–41, 2000, doi: 10.21314/JOR.2000.038.

[6] R. T. Rockafellar and S. Uryasev, “Conditional value-at-risk for general loss distributions,” *Journal of Banking & Finance*, vol. 26, no. 7, pp. 1443–1471, Jul. 2002, doi: 10.1016/S0378-4266(02)00271-6.

[7] A. J. Conejo, M. Carrión, and J. M. Morales, *Decision Making Under Uncertainty in Electricity Markets*. New York, NY, USA: Springer, 2010, doi: 10.1007/978-1-4419-7421-1.

[8] J. M. Morales, A. J. Conejo, H. Madsen, P. Pinson, and M. Zugno, *Integrating Renewables in Electricity Markets*. New York, NY, USA: Springer, 2014, doi: 10.1007/978-1-4614-9411-9.

[9] P. Mohajerin Esfahani and D. Kuhn, “Data-driven distributionally robust optimization using the Wasserstein metric: Performance guarantees and tractable reformulations,” *Mathematical Programming*, vol. 171, no. 1–2, pp. 115–166, Sep. 2019, doi: 10.1007/s10107-017-1172-1.

[10] R. Gao and A. J. Kleywegt, “Distributionally robust stochastic optimization with Wasserstein distance,” *Mathematics of Operations Research*, vol. 48, no. 2, pp. 603–655, May 2023, doi: 10.1287/moor.2022.1275.

[11] C. Zhao and Y. Guan, “Data-driven risk-averse stochastic optimization with Wasserstein metric,” *Operations Research Letters*, vol. 46, no. 2, pp. 262–267, Mar. 2018, doi: 10.1016/j.orl.2018.01.011.

[12] J. Blanchet and K. Murthy, “Quantifying distributional model risk via optimal transport,” *Mathematics of Operations Research*, vol. 44, no. 2, pp. 565–600, May 2019, doi: 10.1287/moor.2018.0936.

[13] D. Kuhn, P. Mohajerin Esfahani, V. A. Nguyen, and S. Shafieezadeh-Abadeh, “Wasserstein distributionally robust optimization: Theory and applications in machine learning,” in *Operations Research & Management Science in the Age of Analytics*. Catonsville, MD, USA: INFORMS, 2019, pp. 130–166, doi: 10.1287/educ.2019.0198.

[14] V. Vovk, A. Gammerman, and G. Shafer, *Algorithmic Learning in a Random World*. New York, NY, USA: Springer, 2005, doi: 10.1007/b106715.

[15] J. Lei, M. G’Sell, A. Rinaldo, R. J. Tibshirani, and L. Wasserman, “Distribution-free predictive inference for regression,” *Journal of the American Statistical Association*, vol. 113, no. 523, pp. 1094–1111, 2018, doi: 10.1080/01621459.2017.1307116.

[16] R. F. Barber, E. J. Candès, A. Ramdas, and R. J. Tibshirani, “Predictive inference with the jackknife+,” *Annals of Statistics*, vol. 49, no. 1, pp. 486–507, Feb. 2021, doi: 10.1214/20-AOS1965.

[17] A. N. Angelopoulos and S. Bates, “A gentle introduction to conformal prediction and distribution-free uncertainty quantification,” arXiv:2107.07511, 2021. [Online]. Available: https://arxiv.org/abs/2107.07511

[18] M. E. Baran and F. F. Wu, “Network reconfiguration in distribution systems for loss reduction and load balancing,” *IEEE Transactions on Power Delivery*, vol. 4, no. 2, pp. 1401–1407, Apr. 1989, doi: 10.1109/61.25627.

[19] M. Farivar and S. H. Low, “Branch flow model: Relaxations and convexification—Part I,” *IEEE Transactions on Power Systems*, vol. 28, no. 3, pp. 2554–2564, Aug. 2013, doi: 10.1109/TPWRS.2013.2255317.

[20] L. Gan, N. Li, U. Topcu, and S. H. Low, “Exact convex relaxation of optimal power flow in radial networks,” *IEEE Transactions on Automatic Control*, vol. 60, no. 1, pp. 72–87, Jan. 2015, doi: 10.1109/TAC.2014.2332712.

[21] S. Ghosh, S. Rahman, and M. Pipattanasomporn, “Distribution voltage regulation through active power curtailment with PV inverters and solar generation forecasts,” *IEEE Transactions on Sustainable Energy*, vol. 8, no. 1, pp. 13–22, Jan. 2017, doi: 10.1109/TSTE.2016.2577559.

[22] L. Hirth, “The market value of variable renewables: The effect of solar wind power variability on their relative price,” *Energy Economics*, vol. 38, pp. 218–236, Jul. 2013, doi: 10.1016/j.eneco.2013.02.004.

[23] L. Hirth and I. Ziegenhagen, “Balancing power and variable renewables: Three links,” *Renewable and Sustainable Energy Reviews*, vol. 50, pp. 1035–1051, Oct. 2015, doi: 10.1016/j.rser.2015.04.180.

[24] F. Ocker and K.-M. Ehrhart, “The ‘German paradox’ in the balancing power markets,” *Renewable and Sustainable Energy Reviews*, vol. 67, pp. 892–898, Jan. 2017, doi: 10.1016/j.rser.2016.09.040.

[25] D. Keles, A. Bublitz, F. Zimmermann, M. Genoese, and W. Fichtner, “Analysis of design options for the electricity market: The German case,” *Applied Energy*, vol. 183, pp. 884–901, Dec. 2016, doi: 10.1016/j.apenergy.2016.08.189.

[26] B. Xu, A. Oudalov, A. Ulbig, G. Andersson, and D. S. Kirschen, “Modeling of lithium-ion battery degradation for cell life assessment,” *IEEE Transactions on Smart Grid*, vol. 9, no. 2, pp. 1131–1140, Mar. 2018, doi: 10.1109/TSG.2016.2578950.

[27] Y. Shi, B. Xu, D. Wang, and B. Zhang, “Using battery storage for peak shaving and frequency regulation: Joint optimization for superlinear gains,” *IEEE Transactions on Power Systems*, vol. 33, no. 3, pp. 2882–2894, May 2018, doi: 10.1109/TPWRS.2017.2749512.

[28] P. Resnick, K. Kuwabara, R. Zeckhauser, and E. Friedman, “Reputation systems,” *Communications of the ACM*, vol. 43, no. 12, pp. 45–48, Dec. 2000, doi: 10.1145/355112.355122.

[29] A. Jøsang, R. Ismail, and C. Boyd, “A survey of trust and reputation systems for online service provision,” *Decision Support Systems*, vol. 43, no. 2, pp. 618–644, Mar. 2007, doi: 10.1016/j.dss.2005.05.019.

[30] Fraunhofer ISE, “Energy-Charts: Public analysis of the German electricity market,” 2026. [Online]. Available: https://www.energy-charts.info. Accessed: Nov. 25, 2026. Series used: day-ahead price (EPEX SPOT DE-LU), system load, PV generation, and wind generation, hourly resolution, 2021–2025.

[31] W. E. Hart, J.-P. Watson, and D. L. Woodruff, “Pyomo: Modeling and solving mathematical programs in Python,” *Mathematical Programming Computation*, vol. 3, no. 3, pp. 219–260, Sep. 2011, doi: 10.1007/s12532-011-0026-8.

[32] Q. Huangfu and J. A. J. Hall, “Parallelizing the dual revised simplex method,” *Mathematical Programming Computation*, vol. 10, no. 1, pp. 119–142, Mar. 2018, doi: 10.1007/s12532-017-0130-5.

[33] H. R. Künsch, “The jackknife and the bootstrap for general stationary observations,” *Annals of Statistics*, vol. 17, no. 3, pp. 1217–1241, Sep. 1989, doi: 10.1214/aos/1176347265.

[34] B. Efron and R. J. Tibshirani, *An Introduction to the Bootstrap*. New York, NY, USA: Chapman & Hall, 1993, doi: 10.1007/978-1-4899-4541-9.

[35] S. Holm, “A simple sequentially rejective multiple test procedure,” *Scandinavian Journal of Statistics*, vol. 6, no. 2, pp. 65–70, 1979.

[36] Netztransparenz.de, “Balancing energy and reBAP data,” 2026. [Online]. Available: https://www.netztransparenz.de. Accessed: Nov. 25, 2026. Series used: aFRR capacity price, reBAP (regelenergiearbeit) imbalance settlement, hourly resolution, 2021–2025.
