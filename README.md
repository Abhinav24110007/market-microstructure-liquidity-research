# Market Microstructure & Liquidity Research

This repository investigates how liquidity, intraday execution-quality proxies, and trading activity behave across volatility, trend, turnover, and calendar regimes in Indian equity markets (`2020-01-01` to `2026-12-15`, $N = 1,720$ trading days) using NIFTY 50 (`^NSEI`), India VIX (`^INDIAVIX`), NSE trading calendar data, and NSE Equity Bhavcopy cross-sectional archives. Understanding how execution friction widens during market stress is critical for quantitative trading and market making, where transaction costs can erode gross alpha. All findings are validated using strictly causal feature construction, non-parametric hypothesis tests (Mann-Whitney $U$, Kruskal-Wallis $H$), 2,000-resample bootstrap 95% confidence intervals, Benjamini-Hochberg FDR correction ($\alpha = 0.05$), and robustness checks excluding the 2020 COVID-19 shock.

---

## Research Pipeline

```
Market Data (NIFTY 50, India VIX, NSE Calendar, NSE Bhavcopy)
    │
    ▼
Data Cleaning & Alignment (timezone-naive dates, EQ filter, deduplication)
    │
    ▼
Causal Feature Engineering (Returns, RV, ATR, RVOL, Amihud, CS & AR Spread Proxies)
    │
    ▼
Regime Classification (Volatility, Liquidity, Trend, Calendar)
    │
    ▼
Empirical Experiments 1–5 (Correlations, Group Comparisons, Quantiles, Calendar)
    │
    ▼
Statistical Inference & FDR Correction (Mann-Whitney, Kruskal-Wallis, Bootstrap CI, BH-FDR)
```

---

## Research Questions
1. **RQ1 (Liquidity vs. Activity):** How do `amihud_illiquidity` and `rvol_20d` relate to `volume` and `turnover_proxy`?
2. **RQ2 (Volatility & Execution):** How do High- vs. Low-VIX regimes affect execution-quality proxies?
3. **RQ3 (Market Regimes):** How do liquidity, volatility, and execution proxies differ across Uptrend, Sideways, and Downtrend regimes?
4. **RQ4 (Trade Size Proxies):** How do execution-cost proxies vary across `turnover_proxy` quartiles?
5. **RQ5 (Calendar Effects):** Do day-of-week, month-end, and monthly F&O expiry-week effects influence liquidity and execution proxies?

---

## Dataset
- **NIFTY 50 (`data/nifty50_daily.csv`):** 1,720 daily OHLCV observations (`^NSEI`).
- **India VIX (`data/india_vix_daily.csv`):** 1,703 daily implied volatility observations (`^INDIAVIX`).
- **NSE Trading Calendar (`data/nse_trading_calendar.csv`):** 1,815 weekdays (1,719 trading days, 96 holidays).
- **NSE Equity Bhavcopy (`data/nse_bhavcopy_daily.csv`):** 19,669 `EQ` rows (`2024-12-02` to `2024-12-13`, 10/10 trading days, 0 missing).
- **Master Research Dataset (`data/master_daily_research.csv`):** 1,720 rows × 48 columns.

---

## Key Results
- **Volatility Regimes (Exp 2):** High-VIX regimes (`vix_close` $$> \text{median}_{60}$$) exhibit significantly wider `hl_range_pct` (Cohen's $$d = 0.5027 $$, $$ p_{\text{BH}} = 4.71 \times 10^{-31} $$) and `abdi_ranaldo_spread` ($$d = 0.3469$$, $$p_{\text{BH}} = 1.56 \times 10^{-5}$$). Conversely, `corwin_schultz_spread` frequently clips to zero at the index level and shows no significant median difference ($p_{\text{BH}} = 0.5200$).
- **Market Trends (Exp 3):** `Downtrend` regimes exhibit the highest realized volatility ($$p_{\text{BH}} = 5.94 \times 10^{-26}$$), widest `hl_range_pct` ($$p_{\text{BH}} = 9.14 \times 10^{-23}$$), and highest `amihud_illiquidity` ($$p_{\text{BH}} = 2.16 \times 10^{-9}$$).
- **Calendar Effects (Exp 5):** `rvol_20d` is significantly higher on month-end days ($$1.1312$$ vs. $$0.9523$$, $$p_{\text{BH}} = 8.36 \times 10^{-9}$$) and Thu/Fri ($$p_{\text{BH}} = 2.62 \times 10^{-8}$$), whereas monthly F&O expiry weeks show no significant effect ($$p_{\text{BH}} = 0.8533$$).
- **Robustness & FDR:** All 15 significant tests remain significant after Benjamini-Hochberg FDR correction; excluding 2020 yields $$d = 0.6427$$ ($$p = 5.50 \times 10^{-35}$$).

---

## Practical Trading Implications
- Scale slippage and spread budgets dynamically upward during High-VIX and Downtrend regimes.
- Schedule large institutional rebalancing during month-end and late-week (Thu/Fri) sessions to capture deeper relative volume.
- Validate low-frequency spread proxies before deploying them in transaction-cost models.

---

## Limitations & Future Work
- **Limitations:** Daily OHLCV proxies (`hl_range_pct`, `corwin_schultz_spread`, `abdi_ranaldo_spread`, `amihud_illiquidity`) are **indirect proxies**, not directly observed Level-2 order-book spreads. The 1,720-day series is index-level (`^NSEI`).
- **Future Work:** Expand NSE Bhavcopy downloads to multi-year panels for cross-sectional Large/Mid/Small-cap regressions.

---

## Installation & Reproduction

```bash
pip install -r requirements.txt
python run_research.py
```

---

## Repository Structure

```text
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── CITATION.cff
├── CHANGELOG.md
├── run_research.py
├── src/
│   ├── __init__.py
│   ├── acquire_data.py
│   ├── feature_engineering.py
│   └── run_experiments.py
├── data/
│   ├── nifty50_daily.csv
│   ├── india_vix_daily.csv
│   ├── nse_trading_calendar.csv
│   ├── nse_bhavcopy_daily.csv
│   └── master_daily_research.csv
├── results/
│   └── summary_metrics.csv
├── plots/
│   ├── exp1_liquidity_vs_activity.png
│   ├── exp2_volatility_vs_execution.png
│   ├── exp3_market_regimes.png
│   ├── exp4_trade_size_quartiles.png
│   └── exp5_calendar_effects.png
└── docs/
    ├── research_design.md
    ├── data_documentation.md
    ├── feature_dictionary.md
    ├── experiment_results.md
    ├── statistical_analysis.md
    └── research_paper.md
```
