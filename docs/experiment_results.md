# Quantitative Research Experiment Results

**Project:** Market Microstructure & Liquidity Research  
**Dataset:** [master_daily_research.csv](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/data/master_daily_research.csv)

---

## Experiment 1 — Liquidity vs. Trading Activity
- **Motivation:** Evaluate how trading activity (`volume`, `turnover_proxy`, `rvol_20d`) co-moves with illiquidity (`amihud_illiquidity`) and intraday execution-width proxies (`hl_range_pct`).
- **Variables Used:** `volume`, `turnover_proxy`, `rvol_20d`, `amihud_illiquidity`, `hl_range_pct`, `vix_close` ($n = 1,672$ non-zero volume days).
- **Methodology:** Pearson $r$ and Spearman $\rho$ correlation analysis.

| Variable Pair | $n$ | Pearson $r$ ($p$-value) | Spearman $\rho$ ($p$-value) |
| :--- | :---: | :---: | :---: |
| `volume` vs. `amihud_illiquidity` | 1,672 | $-0.0544$ ($0.0261$) | $0.0427$ ($0.0807$) |
| `turnover_proxy` vs. `amihud_illiquidity` | 1,672 | $-0.0712$ ($0.0036$) | $-0.1450$ ($2.56 \times 10^{-9}$) |
| `rvol_20d` vs. `hl_range_pct` | 1,672 | $0.2259$ ($8.70 \times 10^{-21}$) | $0.2977$ ($1.45 \times 10^{-35}$) |
| `rvol_20d` vs. `vix_close` | 1,672 | $0.0204$ ($0.4039$) | $0.0750$ ($0.0022$) |
| `volume` vs. `hl_range_pct` | 1,672 | $0.5336$ ($1.17 \times 10^{-123}$) | $0.4721$ ($1.52 \times 10^{-93}$) |

- **Interpretation:** Higher `turnover_proxy` is weakly but significantly associated with lower `amihud_illiquidity` ($\rho = -0.1450$). Conversely, higher `volume` and `rvol_20d` correlate positively with `hl_range_pct` ($\rho = 0.4721$ and $0.2977$), reflecting the classic volume–volatility co-movement.
- **Practical Implications:** High-volume days do not automatically imply tighter intraday price ranges; execution algorithms must account for elevated intraday dispersion during volume surges.
- **Limitations:** `turnover_proxy` is an index-level approximation ($C_t \times V_t$), not true INR market turnover.

![Experiment 1](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/figures/exp1_liquidity_vs_activity.png)

---

## Experiment 2 — Volatility vs. Execution Quality
- **Motivation:** Test whether high-VIX regimes widen execution-quality proxies compared to low-VIX regimes.
- **Variables Used:** `vol_regime` (High: $n = 764$, Low: $n = 920$), `hl_range_pct`, `corwin_schultz_spread`, `abdi_ranaldo_spread`, `amihud_illiquidity`.
- **Methodology:** Mann-Whitney $U$, Welch's $t$-test, Cohen's $d$, rank-biserial $r$, and 2,000-resample bootstrap 95% CIs for median differences.

| Proxy Metric | High Median | Low Median | Median Diff (95% CI) | Mann-Whitney $p$ | Cohen's $d$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `hl_range_pct` | 0.011386 | 0.008501 | $+0.002885$ $[0.002288, 0.003523]$ | $6.73 \times 10^{-32}$ | $0.5027$ |
| `corwin_schultz_spread` | 0.000000 | 0.000000 | $0.000000$ $[-0.000131, 0.000036]$ | $0.4705$ | $0.1289$ |
| `abdi_ranaldo_spread` | 0.007047 | 0.005178 | $+0.001869$ $[0.000901, 0.002815]$ | $1.04 \times 10^{-5}$ | $0.3469$ |
| `amihud_illiquidity` | 0.920199 | 0.749201 | $+0.170997$ $[0.064894, 0.253686]$ | $9.87 \times 10^{-6}$ | $-0.0474$ |

- **Interpretation:** `hl_range_pct` ($d = 0.5027$) and `abdi_ranaldo_spread` ($d = 0.3469$) are significantly wider in High-VIX regimes. However, `corwin_schultz_spread` shows **no significant difference** in median ($p = 0.4705$) because it frequently clips to 0 at the index level.
- **Practical Implications:** Spread-widening and slippage models should scale up during High-VIX regimes, while avoiding reliance on Corwin-Schultz alone for index-level friction estimation.
- **Limitations:** All metrics are OHLCV proxies, not directly observed order-book spreads.

![Experiment 2](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/figures/exp2_volatility_vs_execution.png)

---

## Experiment 3 — Market Regime Analysis
- **Motivation:** Compare liquidity, volatility, and execution proxies across `Uptrend` ($n = 931$), `Sideways` ($n = 295$), and `Downtrend` ($n = 445$) regimes.
- **Methodology:** Kruskal-Wallis $H$ test with $\epsilon^2$ effect size.

| Metric | Uptrend Median | Sideways Median | Downtrend Median | Kruskal-Wallis $H$ ($p$-value) | $\epsilon^2$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `rvol_20d` | 0.9463 | 0.9778 | 0.9662 | $4.6690$ ($0.0969$) | $0.0016$ |
| `rv_20d` | 0.1119 | 0.1302 | 0.1412 | $119.0423$ ($1.41 \times 10^{-26}$) | $0.0702$ |
| `hl_range_pct` | 0.008626 | 0.009322 | 0.011515 | $103.9983$ ($2.61 \times 10^{-23}$) | $0.0612$ |
| `abdi_ranaldo_spread` | 0.005576 | 0.005440 | 0.006895 | $9.9591$ ($0.0069$) | $0.0048$ |
| `amihud_illiquidity` | 0.7549 | 0.8229 | 1.0240 | $41.8331$ ($8.24 \times 10^{-10}$) | $0.0241$ |

- **Interpretation:** `Downtrend` regimes exhibit the highest realized volatility, widest `hl_range_pct`, and highest `amihud_illiquidity`. Relative volume (`rvol_20d`) does **not** differ significantly across trend regimes ($p = 0.0969$).
- **Practical Implications:** Execution costs and adverse-selection risk are asymmetrically higher during downtrends; passive quoting widths should be widened in downtrend regimes.

![Experiment 3](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/figures/exp3_market_regimes.png)

---

## Experiment 4 — Trade Size Proxy Analysis
- **Motivation:** Examine how execution-cost proxies vary across `turnover_proxy` quartiles ($n = 1,705$).
- **Assumptions:** Higher aggregate `turnover_proxy` quartiles represent days with larger institutional/market-wide order flow.
- **Methodology:** Kruskal-Wallis $H$ test across quartiles Q1 (Lowest) to Q4 (Highest).

| Proxy Metric | Q1 Median | Q2 Median | Q3 Median | Q4 Median | Kruskal-Wallis $H$ ($p$-value) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `hl_range_pct` | 0.008633 | 0.008120 | 0.010406 | 0.011608 | $124.4618$ ($8.44 \times 10^{-27}$) |
| `abdi_ranaldo_spread` | 0.005265 | 0.004504 | 0.006502 | 0.007883 | $29.6185$ ($1.66 \times 10^{-6}$) |
| `amihud_illiquidity` | 1.095786 | 0.759824 | 0.861669 | 0.723798 | $48.3432$ ($1.80 \times 10^{-10}$) |

- **Interpretation:** `amihud_illiquidity` decreases from Q1 ($1.0958$) to Q4 ($0.7238$), whereas `hl_range_pct` and `abdi_ranaldo_spread` increase in Q3/Q4, consistent with high-turnover days coinciding with larger price moves.
- **Practical Implications:** Splitting large orders across normal-volume periods helps avoid high-dispersion days, though Amihud price-impact per unit of turnover is lowest on high-turnover days.

![Experiment 4](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/figures/exp4_trade_size_quartiles.png)

---

## Experiment 5 — Calendar Effects
- **Motivation:** Test for day-of-week, month-end ($n = 84$), and monthly F&O expiry-week ($n = 311$) effects on `rvol_20d` and `hl_range_pct`.
- **Results:**
  - **Day of Week:** `rvol_20d` differs significantly across weekdays ($H = 42.4074, p = 1.37 \times 10^{-8}$), rising from Monday ($0.9101$) to Thursday ($1.0052$) and Friday ($1.0089$). `hl_range_pct` shows no weekday effect ($H = 2.4726, p = 0.6495$).
  - **Month-End:** `rvol_20d` is significantly higher on month-end days (median $1.1312$ vs. $0.9523$, $p = 3.98 \times 10^{-9}$), while `hl_range_pct` is marginally higher ($0.009732$ vs. $0.009388$, $p = 0.0613$).
  - **Expiry Week:** **No statistically significant effect** on `rvol_20d` ($p = 0.8533$) or `hl_range_pct` ($p = 0.4290$).
- **Practical Implications:** Month-end rebalancing and late-week (Thu/Fri) sessions provide deeper relative volume for institutional execution without a commensurate spike in intraday range.

![Experiment 5](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/figures/exp5_calendar_effects.png)
