# Statistical Analysis Methodology & Diagnostics

**Project:** Market Microstructure & Liquidity Research  
**Script:** [run_experiments.py](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/run_experiments.py)  
**Dataset:** [master_daily_research.csv](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/data/master_daily_research.csv) ($N = 1,720$ trading days, `2020-01-01` to `2026-12-15`)

---

## 1. Statistical Testing Framework
Because financial return, volume, and microstructure proxy distributions exhibit heavy tails, skewness, and zero-inflation (e.g., `corwin_schultz_spread` clipped at 0), this study pairs **non-parametric** tests (primary) with **parametric** benchmarks where informative:
- **Correlation Analysis (Exp 1):** Pearson $r$ (linear) and Spearman $\rho$ (monotonic rank).
- **Two-Group Comparisons (Exp 2, Exp 5):** Two-sided Mann-Whitney $U$ test (primary), Welch's $t$-test (parametric sensitivity), Cohen's $d$ (standardized mean difference), rank-biserial correlation $r$, and 2,000-resample bootstrap 95% confidence intervals for the difference in medians.
- **Multi-Group Comparisons (Exp 3, Exp 4, Exp 5):** Kruskal-Wallis $H$ test with epsilon-squared ($\epsilon^2$) effect size.

---

## 2. Robustness Checks
1. **Exclusion of 2020 COVID-19 Shock (`date >= 2021-01-01`):**
   - Re-testing `hl_range_pct` across `vol_regime` (High: $n = 685$, Low: $n = 769$) yields High median $= 0.010832$ vs. Low median $= 0.007951$ (Mann-Whitney $p = 5.50 \times 10^{-35}$, Cohen's $d = 0.6427$). The volatility–execution-proxy relationship is **not** driven solely by the 2020 crash.

---

## 3. Sensitivity Analysis
1. **Alternative Volatility Regime Definition (`rv_20d` > 60-day rolling median instead of `vix_close`):**
   - Comparing `hl_range_pct` across realized-volatility regimes (High: $n = 833$, Low: $n = 867$) yields High median $= 0.010865$ vs. Low median $= 0.008473$ (Mann-Whitney $p = 5.12 \times 10^{-23}$, Cohen's $d = 0.4237$). Results are consistent across implied and realized volatility definitions.

---

## 4. Explicit Regime Classification Rules
- **Volatility Regime (`vol_regime`):** `"High"` if `vix_close` $> \text{median}_{60}(\text{vix\_close})$ (60-day causal rolling median, minimum 20 observations), else `"Low"`.
- **Liquidity Regime (`liq_regime`):** `"High"` if `rvol_20d` $\ge 1.0$ (daily volume at or above its 20-day rolling mean), else `"Low"`.
- **Trend Regime (`trend_regime`):** `"Uptrend"` if `close` $> \text{SMA}_{50}$ and $\text{SMA}_{20} > \text{SMA}_{50}$; `"Downtrend"` if `close` $< \text{SMA}_{50}$ and $\text{SMA}_{20} < \text{SMA}_{50}$; else `"Sideways"`.

---

## 5. Multiple-Hypothesis Correction (Benjamini-Hochberg FDR)
To control the false discovery rate across all 21 inferential hypothesis tests in Experiments 1–5, we apply the Benjamini-Hochberg (BH) procedure at $\alpha = 0.05$.

| Hypothesis Test | Raw $p$-value | BH-Adjusted $p$-value | Significant ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: |
| Exp 1: `volume` vs. `hl_range_pct` (Spearman) | $1.522 \times 10^{-93}$ | $3.197 \times 10^{-92}$ | Yes |
| Exp 1: `rvol_20d` vs. `hl_range_pct` (Spearman) | $1.455 \times 10^{-35}$ | $1.527 \times 10^{-34}$ | Yes |
| Exp 2: `hl_range_pct` by `vol_regime` (MW) | $6.733 \times 10^{-32}$ | $4.713 \times 10^{-31}$ | Yes |
| Exp 4: `hl_range_pct` by turnover quartile (KW) | $8.440 \times 10^{-27}$ | $4.431 \times 10^{-26}$ | Yes |
| Exp 3: `rv_20d` by `trend_regime` (KW) | $1.413 \times 10^{-26}$ | $5.937 \times 10^{-26}$ | Yes |
| Exp 3: `hl_range_pct` by `trend_regime` (KW) | $2.613 \times 10^{-23}$ | $9.144 \times 10^{-23}$ | Yes |
| Exp 4: `amihud_illiquidity` by turnover quartile (KW) | $1.800 \times 10^{-10}$ | $5.399 \times 10^{-10}$ | Yes |
| Exp 3: `amihud_illiquidity` by `trend_regime` (KW) | $8.242 \times 10^{-10}$ | $2.164 \times 10^{-9}$ | Yes |
| Exp 1: `turnover_proxy` vs. `amihud` (Spearman) | $2.563 \times 10^{-9}$ | $5.979 \times 10^{-9}$ | Yes |
| Exp 5: `rvol_20d` by `month_end` (MW) | $3.980 \times 10^{-9}$ | $8.357 \times 10^{-9}$ | Yes |
| Exp 5: `rvol_20d` by `day_of_week` (KW) | $1.373 \times 10^{-8}$ | $2.622 \times 10^{-8}$ | Yes |
| Exp 4: `abdi_ranaldo_spread` by turnover quartile (KW) | $1.660 \times 10^{-6}$ | $2.905 \times 10^{-6}$ | Yes |
| Exp 2: `amihud_illiquidity` by `vol_regime` (MW) | $9.866 \times 10^{-6}$ | $1.557 \times 10^{-5}$ | Yes |
| Exp 2: `abdi_ranaldo_spread` by `vol_regime` (MW) | $1.038 \times 10^{-5}$ | $1.557 \times 10^{-5}$ | Yes |
| Exp 3: `abdi_ranaldo_spread` by `trend_regime` (KW) | $6.877 \times 10^{-3}$ | $9.628 \times 10^{-3}$ | Yes |
| Exp 5: `hl_range_pct` by `month_end` (MW) | $0.0613$ | $0.0805$ | No |
| Exp 3: `rvol_20d` by `trend_regime` (KW) | $0.0969$ | $0.1196$ | No |
| Exp 5: `hl_range_pct` by `expiry_week` (MW) | $0.4290$ | $0.5005$ | No |
| Exp 2: `corwin_schultz_spread` by `vol_regime` (MW) | $0.4705$ | $0.5200$ | No |
| Exp 5: `hl_range_pct` by `day_of_week` (KW) | $0.6495$ | $0.6820$ | No |
| Exp 5: `rvol_20d` by `expiry_week` (MW) | $0.8533$ | $0.8533$ | No |

**Conclusion:** All 15 tests that were significant at $\alpha = 0.05$ remain significant after BH-FDR correction, and all 6 non-significant tests remain non-significant. **The study's conclusions remain completely unchanged after multiple-hypothesis correction.**

---

## 6. Threats to Validity
- **Internal Validity:** Observational daily time-series design cannot establish strict causality; volume, volatility, and intraday range co-move endogenously.
- **External Validity:** Findings are derived from Indian equity index data (`^NSEI`, `^INDIAVIX`) over `2020-01-01` to `2026-12-15` and may not transfer directly to single-stock small-cap equities or non-Indian markets.
- **Construct Validity:** `hl_range_pct`, `corwin_schultz_spread`, `abdi_ranaldo_spread`, and `amihud_illiquidity` are **proxies** constructed from daily OHLCV data, not directly observed Level-2 bid-ask spreads or realized execution costs.
- **Data Limitations:** 14 days in `^NSEI` report `volume = 0`; `corwin_schultz_spread` frequently clips to 0 at the index level; NSE Bhavcopy cross-sectional data covers a 10-day window (`2024-12-02` to `2024-12-13`).
- **Generalizability:** Index-level liquidity and range dynamics generalize best to large-cap index futures/ETFs rather than illiquid single-name cash equities.
