# Feature Dictionary: Master Daily Research Dataset

**Dataset:** [master_daily_research.csv](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/data/master_daily_research.csv)  
**Generator:** [feature_engineering.py](file:///c:/Market%20Microstructure%20%26%20Liquidity%20Research/feature_engineering.py)

---

## 1. Variable Classification Taxonomy

Every variable in `master_daily_research.csv` falls into one of three categories:
1. **Directly Observed Variables:** Raw prices, volumes, index levels, and calendar flags recorded directly from exchange or data-vendor feeds without transformation.
2. **Derived Variables:** Deterministic mathematical transformations of directly observed variables (e.g., returns, rolling standard deviations, moving-average regimes, calendar indicators) that do not attempt to infer unobserved microstructure quantities.
3. **Proxy Variables:** Indirect estimators of **unobserved** microstructure quantities (such as bid-ask spreads, market impact, or aggregate turnover) constructed from daily OHLCV data because Level-2/Level-3 order-book data is unavailable. **Proxy variables are not directly observed bid-ask spreads or realized execution costs.**

---

## 2. Directly Observed Variables

| Variable | Source | Category | Description |
| :--- | :--- | :--- | :--- |
| `date` | NIFTY 50 | Directly Observed | Trading date (`YYYY-MM-DD`, timezone-naive) |
| `open`, `high`, `low`, `close`, `adj_close`, `volume` | NIFTY 50 | Directly Observed | Daily index OHLC, adjusted close, and traded volume |
| `vix_open`, `vix_high`, `vix_low`, `vix_close`, `vix_adj_close` | India VIX | Directly Observed | Daily implied volatility index OHLC and adjusted close |
| `is_trading_day`, `day_of_week` | NSE Calendar | Directly Observed | Trading day flag and weekday name |
| `bhav_stock_count` | NSE Bhavcopy | Directly Observed | Number of unique `EQ` series stocks traded on day $t$ |
| `bhav_total_volume`, `bhav_total_turnover`, `bhav_total_trades` | NSE Bhavcopy | Directly Observed | Cross-sectional sum of `EQ` volume, INR turnover, and trade count |

---

## 2. Engineered Research Variables

### 2.1 Market Returns
- **`log_return`**: $r_t = \ln(C_t / C_{t-1})$  
  - *Usefulness:* Time-additive return measure standard in volatility and microstructure modeling.  
  - *Assumptions:* Continuous compounding; `NaN` on the first observation.
- **`arith_return`**: $R_t = (C_t - C_{t-1}) / C_{t-1}$  
  - *Usefulness:* Direct percentage price change for PnL and execution cost comparisons.  
  - *Assumptions:* `NaN` on the first observation.
- **`overnight_return`**: $r^{on}_t = \ln(O_t / C_{t-1})$  
  - *Usefulness:* Captures overnight gap risk and information arrival between market close and next open.  
  - *Assumptions:* Uses index open vs. prior close; `NaN` on the first observation.
- **`intraday_return`**: $r^{id}_t = \ln(C_t / O_t)$  
  - *Usefulness:* Isolates continuous-session price movement from overnight gaps.  
  - *Assumptions:* Assumes $O_t > 0$ and $C_t > 0$.

### 2.2 Volatility
- **`std_5d`, `std_10d`, `std_20d`**: $\sigma^{(w)}_t = \text{std}(r_{t-w+1:t})$ for $w \in \{5, 10, 20\}$  
  - *Usefulness:* Unannualized short- and medium-horizon return dispersion.  
  - *Assumptions:* Sample standard deviation (`ddof=1`); `NaN` during initial $w$ days.
- **`rv_5d`, `rv_10d`, `rv_20d`**: $RV^{(w)}_t = \sigma^{(w)}_t \times \sqrt{252}$  
  - *Usefulness:* Annualized realized volatility comparable to India VIX.  
  - *Assumptions:* 252 trading days per year; i.i.d. daily return scaling.
- **`true_range`**: $TR_t = \max(H_t - L_t, |H_t - C_{t-1}|, |L_t - C_{t-1}|)$  
  - *Usefulness:* Captures full daily price range including overnight gaps.  
  - *Assumptions:* On day 1 ($C_{t-1}$ missing), defaults to $H_t - L_t$.
- **`atr_14d`**: $ATR_t = \frac{1}{14} \sum_{k=0}^{13} TR_{t-k}$  
  - *Usefulness:* Smoothed measure of absolute daily price movement (in index points).  
  - *Assumptions:* Simple 14-day rolling mean; `NaN` for first 13 rows.
- **`parkinson_vol`**: $\sigma^{Park}_t = \sqrt{\frac{1}{4 \ln 2} \left(\ln \frac{H_t}{L_t}\right)^2}$  
  - *Usefulness:* Range-based daily volatility estimator more efficient than close-to-close returns.  
  - *Assumptions:* Continuous trading without jumps; $H_t \ge L_t > 0$.

### 2.3 Liquidity
- **`turnover_proxy`**: $TV^{proxy}_t = C_t \times V_t$  
  - *Usefulness:* Approximates daily traded value when index-level INR turnover is not reported by Yahoo Finance.  
  - *Assumptions:* Index close $\times$ index volume is proportional to aggregate market turnover.
- **`avg_volume_20d`**, **`avg_turnover_proxy_20d`**: 20-day rolling means of `volume` and `turnover_proxy`.  
  - *Usefulness:* Baseline liquidity benchmarks for normalizing daily activity.  
  - *Assumptions:* `NaN` for first 19 rows.
- **`rvol_20d`**: $RVOL_t = V_t / \text{avg\_volume\_20d}_t$  
  - *Usefulness:* Identifies abnormally high or low volume days relative to recent history.  
  - *Assumptions:* `NaN` when `avg_volume_20d` is 0 or missing.
- **`amihud_illiquidity`**: $ILLIQ_t = \frac{|r_t|}{TV^{proxy}_t} \times 10^{12}$  
  - *Usefulness:* Classic price-impact-per-unit-volume illiquidity proxy (Amihud, 2002).  
  - *Assumptions:* Scaled by $10^{12}$ for numerical readability; `NaN` when `turnover_proxy` is 0.

### 2.4 Spread / Execution Proxies *(Proxy Variables — Not Directly Observed)*

> [!IMPORTANT]
> All variables in this section are **proxy variables** derived from daily OHLC prices. None of them are directly observed bid-ask spreads, quoted depths, or realized execution costs from Level-2 order-book data.

- **`hl_range_pct`** *(Proxy)*: $S^{HL}_t = (H_t - L_t) / \left(\frac{H_t + L_t}{2}\right)$  
  - *Usefulness:* Simple intraday range-to-midpoint proxy for execution width.  
  - *Assumptions:* Assumes intraday high-low range scales monotonically with trading friction.  
  - *When Reliable:* Useful for broad cross-sectional or time-series ranking of intraday price dispersion under normal trading hours.  
  - *Limitations:* Strongly conflates fundamental return volatility with bid-ask spread; acts as a noisy upper bound rather than a true spread. **Explicitly a proxy, not a directly observed bid-ask spread.**
- **`corwin_schultz_spread`** *(Proxy)*: $S^{CS}_t = \max\left(0, \frac{2(e^\alpha - 1)}{1 + e^\alpha}\right)$ (Corwin & Schultz, 2012)  
  - *Usefulness:* Attempts to separate bid-ask spread from fundamental variance using 2-day high-low price ratios.  
  - *Assumptions:* Constant return variance across two consecutive days; continuous trading; daily high is buyer-initiated and daily low is seller-initiated.  
  - *When Reliable:* Most reliable for liquid, actively traded equities during periods without large overnight gaps or regime shifts.  
  - *Limitations:* Overnight jumps, discrete tick sizes, and low-volume days can bias $\alpha$ downward (often clipping to 0, as seen in the median of `0.000000`). **Explicitly a proxy, not a directly observed bid-ask spread.**
- **`abdi_ranaldo_spread`** *(Proxy)*: $S^{AR}_t = 2\sqrt{\max\left(0, (c_t - \eta_t)(c_t - \eta_{t-1})\right)}$, where $\eta_t = \frac{\ln H_t + \ln L_t}{2}$ (Abdi & Ranaldo, 2017, causal formulation)  
  - *Usefulness:* Estimates effective spread using close-to-mid-range covariances without requiring tick data.  
  - *Assumptions:* Efficient price follows a random walk; bid-ask bounce is independent of fundamental price innovations; causal $\eta_{t-1}$ substitutes for $\eta_{t+1}$ to avoid look-ahead bias.  
  - *When Reliable:* Performs well when closing prices experience bid-ask bounce around the daily mid-range and overnight gaps are moderate.  
  - *Limitations:* At the index level (`^NSEI`), closing prices do not exhibit single-stock bid-ask bounce, so $S^{AR}_t$ reflects close-to-mid-range persistence rather than true quoted spreads. **Explicitly a proxy, not a directly observed bid-ask spread.**
- **`bhav_median_hl_spread_proxy`** *(Proxy)*: Cross-sectional median of $(H_{i,t} - L_{i,t}) / ((H_{i,t} + L_{i,t})/2)$ across `EQ` stocks in NSE Bhavcopy.  
  - *Usefulness:* Captures market-wide typical intraday dispersion across individual equities.  
  - *Assumptions & Limitations:* Same volatility-conflation limitations as `hl_range_pct`; available only for dates covered by Bhavcopy. **Explicitly a proxy, not a directly observed bid-ask spread.**

### 2.5 Market Regime Variables
- **`vol_regime`**: `"High"` if `vix_close` > 60-day rolling median of `vix_close` (min 20 periods), else `"Low"`.  
  - *Usefulness:* Separates calm vs. stressed implied-volatility regimes without look-ahead bias.  
  - *Assumptions:* `NaN` during initial 20-day warm-up or when `vix_close` is missing.
- **`liq_regime`**: `"High"` if `rvol_20d >= 1.0`, else `"Low"`.  
  - *Usefulness:* Classifies above-average vs. below-average market participation days.  
  - *Assumptions:* `NaN` during initial 19-day warm-up.
- **`trend_regime`**: `"Uptrend"` if `close > SMA_50` and `SMA_20 > SMA_50`; `"Downtrend"` if `close < SMA_50` and `SMA_20 < SMA_50`; else `"Sideways"`.  
  - *Usefulness:* Objective moving-average trend classification.  
  - *Assumptions:* `NaN` during initial 49-day warm-up.

### 2.6 Calendar Variables
- **`day_of_week_num`**: Integer weekday (`0` = Monday to `4` = Friday).
- **`month`**: Calendar month (`1` to `12`).
- **`is_month_end`**: `True` if the date is the last observed trading day of that `(year, month)`.
- **`is_expiry_week`**: `True` if the date falls between Monday and the last Thursday of the calendar month (standard NSE monthly F&O expiry week).
