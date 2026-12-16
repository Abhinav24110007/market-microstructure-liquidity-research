# Market Microstructure, Liquidity Dynamics, and Execution-Quality Proxies in Indian Equities: An Empirical Study

## Abstract
This study empirically investigates the determinants of liquidity, intraday execution-quality proxies, and trading activity in Indian equity markets over `2020-01-01` to `2026-12-15` ($N = 1,720$ trading days) using NIFTY 50 (`^NSEI`), India VIX (`^INDIAVIX`), NSE trading calendar data, and NSE Equity Bhavcopy cross-sectional aggregates. Because Level-2 order-book data is unavailable, we evaluate strictly causal OHLCV-based proxies—including High-Low range (`hl_range_pct`), Corwin-Schultz spread, causal Abdi-Ranaldo spread, and Amihud illiquidity—across volatility, trend, turnover, and calendar regimes. Non-parametric tests with Benjamini-Hochberg FDR correction ($\alpha = 0.05$) show that High-VIX regimes (`vix_close` $> \text{median}_{60}$) exhibit significantly wider `hl_range_pct` (Cohen's $d = 0.5027$, $p_{\text{BH}} = 4.71 \times 10^{-31}$) and `abdi_ranaldo_spread` ($d = 0.3469$, $p_{\text{BH}} = 1.56 \times 10^{-5}$), while `corwin_schultz_spread` shows no significant median difference ($p_{\text{BH}} = 0.5200$). Downtrend regimes exhibit the highest volatility and widest execution proxies, and month-end sessions display significantly elevated relative volume ($p_{\text{BH}} = 8.36 \times 10^{-9}$), whereas monthly F&O expiry weeks show no significant effect. All conclusions remain unchanged after BH-FDR correction and robustness checks excluding 2020.

---

## 1. Introduction
Execution quality and transaction cost management are central to quantitative trading and market making. Even small misestimations of bid-ask spreads or slippage can erode gross alpha. In emerging markets such as India, where free public Level-2 tick data is scarce, researchers and practitioners rely on daily OHLCV-based microstructure proxies. This paper systematically evaluates how these proxies behave across volatility, trend, liquidity, and calendar regimes in the Indian equity market.

---

## 2. Literature / Background
Market microstructure theory links bid-ask spreads to order-processing costs, inventory holding risk, and adverse selection (Amihud, 2002). When tick-level quotes are unavailable, low-frequency estimators—such as Corwin and Schultz (2012) using 2-day high-low ratios and Abdi and Ranaldo (2017) using close-to-mid-range covariances—provide proxy estimates of effective spreads, while Amihud's (2002) illiquidity ratio measures price impact per unit of turnover.

---

## 3. Research Questions
1. **RQ1:** How do liquidity measures (`amihud_illiquidity`, `rvol_20d`) relate to trading activity (`volume`, `turnover_proxy`)?
2. **RQ2:** How do High- vs. Low-volatility regimes affect execution-quality proxies?
3. **RQ3:** How do liquidity, volatility, and execution proxies differ across Uptrend, Sideways, and Downtrend regimes?
4. **RQ4:** How do execution-cost proxies vary across turnover-proxy quartiles?
5. **RQ5:** Do day-of-week, month-end, and monthly F&O expiry-week calendar effects influence liquidity and execution proxies?

---

## 4. Data
The master dataset ([master_daily_research.csv](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/data/master_daily_research.csv)) merges:
- **NIFTY 50 (`^NSEI`):** 1,720 daily OHLCV observations (`2020-01-01` to `2026-12-15`).
- **India VIX (`^INDIAVIX`):** 1,703 daily observations.
- **NSE Trading Calendar:** 1,815 weekdays (1,719 trading days, 96 holidays).
- **NSE Equity Bhavcopy:** 19,669 `EQ` rows (`2024-12-02` to `2024-12-13`, 10/10 trading days, 0 missing), aggregated to daily cross-sectional market metrics.

---

## 5. Methodology
Variables are classified into **Directly Observed**, **Derived**, and **Proxy** variables ([feature_dictionary.md](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/feature_dictionary.md)). Regimes are defined via strictly causal rules:
- **Volatility Regime:** `High` if `vix_close` $> \text{median}_{60}(\text{vix\_close})$, else `Low`.
- **Liquidity Regime:** `High` if `rvol_20d` $\ge 1.0$, else `Low`.
- **Trend Regime:** `Uptrend` (`close` $> \text{SMA}_{50}$ and $\text{SMA}_{20} > \text{SMA}_{50}$), `Downtrend` (`close` $< \text{SMA}_{50}$ and $\text{SMA}_{20} < \text{SMA}_{50}$), else `Sideways`.

---

## 6. Experiments
Five empirical experiments were executed in [run_experiments.py](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/run_experiments.py): (1) Liquidity vs. Trading Activity correlations, (2) High vs. Low VIX regime comparisons, (3) Market Trend regime comparisons, (4) Turnover-proxy quartile analysis, and (5) Calendar effects (day-of-week, month-end, expiry week).

---

## 7. Statistical Analysis
Non-parametric tests (Spearman $\rho$, Mann-Whitney $U$, Kruskal-Wallis $H$) serve as primary inference due to heavy-tailed, skewed, and zero-inflated proxy distributions, paired with Welch's $t$-test, Cohen's $d$, $\epsilon^2$, and 2,000-resample bootstrap 95% CIs. Benjamini-Hochberg FDR correction ($\alpha = 0.05$) was applied across all 21 inferential tests ([statistical_analysis.md](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/statistical_analysis.md)).

---

## 8. Results
- **Exp 1:** `turnover_proxy` correlates negatively with `amihud_illiquidity` ($\rho = -0.1450, p_{\text{BH}} = 5.98 \times 10^{-9}$), while `volume` correlates positively with `hl_range_pct` ($\rho = 0.4721, p_{\text{BH}} = 3.20 \times 10^{-92}$).
- **Exp 2:** High-VIX regimes show wider `hl_range_pct` ($+0.002885$, $d = 0.5027$, $p_{\text{BH}} = 4.71 \times 10^{-31}$) and `abdi_ranaldo_spread` ($+0.001869$, $d = 0.3469$, $p_{\text{BH}} = 1.56 \times 10^{-5}$), but `corwin_schultz_spread` shows no median difference ($p_{\text{BH}} = 0.5200$).
- **Exp 3:** `Downtrend` regimes have the highest `rv_20d` ($p_{\text{BH}} = 5.94 \times 10^{-26}$), `hl_range_pct` ($p_{\text{BH}} = 9.14 \times 10^{-23}$), and `amihud_illiquidity` ($p_{\text{BH}} = 2.16 \times 10^{-9}$); `rvol_20d` does not differ ($p_{\text{BH}} = 0.1196$).
- **Exp 4:** `amihud_illiquidity` declines from Q1 ($1.0958$) to Q4 ($0.7238$, $p_{\text{BH}} = 5.40 \times 10^{-10}$), while `hl_range_pct` rises in Q3/Q4 ($p_{\text{BH}} = 4.43 \times 10^{-26}$).
- **Exp 5:** `rvol_20d` is higher on Thu/Fri ($p_{\text{BH}} = 2.62 \times 10^{-8}$) and month-end days ($1.1312$ vs. $0.9523$, $p_{\text{BH}} = 8.36 \times 10^{-9}$). Expiry week has no significant effect on `rvol_20d` ($p_{\text{BH}} = 0.8533$) or `hl_range_pct` ($p_{\text{BH}} = 0.5005$).

---

## 9. Discussion
The results highlight a key distinction for quantitative execution: higher trading volume and turnover reduce price impact per unit of value (`amihud_illiquidity`), yet simultaneously coincide with wider intraday price ranges (`hl_range_pct`) due to volume–volatility co-movement. Furthermore, the failure of `corwin_schultz_spread` to distinguish VIX regimes at the index level underscores the importance of validating proxy behavior before deploying them in transaction-cost models.

---

## 10. Threats to Validity
- **Internal Validity:** Observational time-series design cannot isolate causal direction between volume and volatility.
- **External Validity:** Index-level findings (`^NSEI`) may not generalize directly to illiquid small-cap equities or non-Indian markets.
- **Construct Validity:** All spread and impact metrics are OHLCV proxies, not directly observed Level-2 order-book spreads.
- **Data Limitations:** 14 zero-volume index days; 10-day Bhavcopy cross-sectional window.
- **Generalizability:** Most applicable to large-cap index futures and ETFs.

---

## 11. Limitations
Without Level-2 tick data, quoted depth, queue position, and realized implementation shortfall cannot be directly measured. Index-level `corwin_schultz_spread` frequently clips to zero, limiting its sensitivity.

---

## 12. Conclusion
Volatility and trend regimes—particularly High-VIX and Downtrend periods—are the strongest drivers of execution-proxy widening in Indian equities, while month-end and late-week sessions offer elevated relative volume. All findings are robust to excluding 2020, switching to realized-volatility regimes, and Benjamini-Hochberg FDR correction.

---

## 13. References
1. Abdi, F., & Ranaldo, A. (2017). A simple estimation of bid-ask spreads from daily close, high, and low prices. *Review of Financial Studies*, 30(12), 4437–4480.
2. Amihud, Y. (2002). Illiquidity and stock returns: cross-section and time-series effects. *Journal of Financial Markets*, 5(1), 31–56.
3. Corwin, S. A., & Schultz, P. (2012). A simple way to estimate bid-ask spreads from daily high and low prices. *The Journal of Finance*, 67(2), 719–760.
