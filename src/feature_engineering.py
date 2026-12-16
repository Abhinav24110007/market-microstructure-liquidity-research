"""
Feature Engineering & Market Metric Construction Module
Project: Market Microstructure & Liquidity Research

Transforms cleaned datasets (NIFTY 50, India VIX, NSE Trading Calendar,
and NSE Equity Bhavcopy daily aggregates) into a master daily research dataset.

Note: No hypothesis testing, regressions, statistical inference, or experiments
are performed here.
"""

import os
import json
import numpy as np
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def load_cleaned_datasets() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load cleaned CSV datasets from the data/ directory."""
    nifty = pd.read_csv(os.path.join(DATA_DIR, "nifty50_daily.csv"), parse_dates=["date"])
    vix = pd.read_csv(os.path.join(DATA_DIR, "india_vix_daily.csv"), parse_dates=["date"])
    cal = pd.read_csv(os.path.join(DATA_DIR, "nse_trading_calendar.csv"), parse_dates=["date"])

    bhav_path = os.path.join(DATA_DIR, "nse_bhavcopy_daily.csv")
    if os.path.exists(bhav_path):
        bhav = pd.read_csv(bhav_path, parse_dates=["date"], low_memory=False)
    else:
        bhav = pd.DataFrame(columns=["date"])

    return nifty, vix, cal, bhav


def aggregate_bhavcopy_daily(bhav: pd.DataFrame) -> pd.DataFrame:
    """Aggregate stock-level Bhavcopy data to daily cross-sectional market metrics."""
    if bhav.empty or "date" not in bhav.columns:
        return pd.DataFrame(columns=["date"])

    df = bhav.copy()
    # Cross-sectional per-stock proxies where valid
    valid_hl = (df["hghpric"] > 0) & (df["lwpric"] > 0) & (df["hghpric"] >= df["lwpric"])
    df["stock_hl_spread"] = np.where(
        valid_hl,
        (df["hghpric"] - df["lwpric"]) / ((df["hghpric"] + df["lwpric"]) / 2.0),
        np.nan,
    )

    if "prvsclsgpric" in df.columns:
        valid_amihud = (df["clspric"] > 0) & (df["prvsclsgpric"] > 0) & (df["ttltrfval"] > 0)
        abs_ret = np.where(valid_amihud, np.abs(np.log(df["clspric"] / df["prvsclsgpric"])), np.nan)
        df["stock_amihud"] = np.where(valid_amihud, (abs_ret / df["ttltrfval"]) * 1e9, np.nan)
    else:
        df["stock_amihud"] = np.nan

    agg = (
        df.groupby("date", as_index=False)
        .agg(
            bhav_stock_count=("tckrsymb", "nunique"),
            bhav_total_volume=("ttltradgvol", "sum"),
            bhav_total_turnover=("ttltrfval", "sum"),
            bhav_total_trades=("ttlnboftxsexctd", "sum"),
            bhav_median_hl_spread_proxy=("stock_hl_spread", "median"),
            bhav_median_amihud=("stock_amihud", "median"),
        )
    )
    return agg


def compute_corwin_schultz_spread(high: pd.Series, low: pd.Series) -> pd.Series:
    """
    Corwin-Schultz (2012) high-low bid-ask spread estimator using 2-day rolling
    high and low prices. Floored at 0.
    """
    h2 = high.rolling(2).max()
    l2 = low.rolling(2).min()

    # Beta: sum of squared log(H/L) over 2 consecutive days
    log_hl_sq = (np.log(high / low)) ** 2
    beta = log_hl_sq.rolling(2).sum()

    # Gamma: squared log(H2/L2) over 2-day window
    gamma = (np.log(h2 / l2)) ** 2

    denom = 3.0 - 2.0 * np.sqrt(2.0)
    alpha = (np.sqrt(2.0 * beta) - np.sqrt(beta)) / denom - np.sqrt(gamma / denom)
    spread = 2.0 * (np.exp(alpha) - 1.0) / (1.0 + np.exp(alpha))
    return spread.clip(lower=0.0)


def compute_abdi_ranaldo_spread(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    """
    Causal 2-day Abdi-Ranaldo (2017) close-high-low spread estimator:
    S_t = 2 * sqrt(max(0, (c_t - eta_t) * (c_t - eta_{t-1})))
    where eta_t = 0.5 * (ln(H_t) + ln(L_t)).
    """
    c = np.log(close)
    eta = 0.5 * (np.log(high) + np.log(low))
    eta_prev = eta.shift(1)
    inner = (c - eta) * (c - eta_prev)
    return 2.0 * np.sqrt(inner.clip(lower=0.0))


def build_master_dataset() -> tuple[pd.DataFrame, dict]:
    """Merge datasets and construct all research-ready features."""
    nifty, vix, cal, bhav = load_cleaned_datasets()

    # Base: NIFTY 50 sorted chronologically
    df = nifty.sort_values("date").reset_index(drop=True)

    # Merge India VIX
    vix_renamed = vix.rename(
        columns={
            "open": "vix_open",
            "high": "vix_high",
            "low": "vix_low",
            "close": "vix_close",
            "adj_close": "vix_adj_close",
        }
    )[["date", "vix_open", "vix_high", "vix_low", "vix_close", "vix_adj_close"]]
    df = df.merge(vix_renamed, on="date", how="left")

    # Merge Trading Calendar
    cal_sub = cal[["date", "is_trading_day", "day_of_week"]].drop_duplicates(subset=["date"])
    df = df.merge(cal_sub, on="date", how="left")

    # Merge Bhavcopy daily aggregates
    bhav_agg = aggregate_bhavcopy_daily(bhav)
    if not bhav_agg.empty:
        df = df.merge(bhav_agg, on="date", how="left")

    # --- 1. Market Returns ---
    prev_close = df["close"].shift(1)
    df["log_return"] = np.log(df["close"] / prev_close)
    df["arith_return"] = (df["close"] - prev_close) / prev_close
    df["overnight_return"] = np.log(df["open"] / prev_close)
    df["intraday_return"] = np.log(df["close"] / df["open"])

    # --- 2. Volatility ---
    for w in (5, 10, 20):
        df[f"std_{w}d"] = df["log_return"].rolling(w).std()
        df[f"rv_{w}d"] = df[f"std_{w}d"] * np.sqrt(252.0)

    tr1 = df["high"] - df["low"]
    tr2 = (df["high"] - prev_close).abs()
    tr3 = (df["low"] - prev_close).abs()
    df["true_range"] = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    df["atr_14d"] = df["true_range"].rolling(14).mean()
    df["parkinson_vol"] = np.sqrt((1.0 / (4.0 * np.log(2.0))) * (np.log(df["high"] / df["low"]) ** 2))

    # --- 3. Liquidity ---
    df["turnover_proxy"] = df["close"] * df["volume"]
    df["avg_volume_20d"] = df["volume"].rolling(20).mean()
    df["avg_turnover_proxy_20d"] = df["turnover_proxy"].rolling(20).mean()
    df["rvol_20d"] = np.where(df["avg_volume_20d"] > 0, df["volume"] / df["avg_volume_20d"], np.nan)
    df["amihud_illiquidity"] = np.where(
        df["turnover_proxy"] > 0,
        (df["log_return"].abs() / df["turnover_proxy"]) * 1e12,
        np.nan,
    )

    # --- 4. Spread / Execution Proxies ---
    mid_hl = (df["high"] + df["low"]) / 2.0
    df["hl_range_pct"] = (df["high"] - df["low"]) / mid_hl
    df["corwin_schultz_spread"] = compute_corwin_schultz_spread(df["high"], df["low"])
    df["abdi_ranaldo_spread"] = compute_abdi_ranaldo_spread(df["high"], df["low"], df["close"])

    # --- 5. Market Regime Variables ---
    vix_med_60 = df["vix_close"].rolling(60, min_periods=20).median()
    df["vol_regime"] = np.where(
        df["vix_close"].notna() & vix_med_60.notna(),
        np.where(df["vix_close"] > vix_med_60, "High", "Low"),
        None,
    )

    df["liq_regime"] = np.where(
        df["rvol_20d"].notna(),
        np.where(df["rvol_20d"] >= 1.0, "High", "Low"),
        None,
    )

    sma_20 = df["close"].rolling(20).mean()
    sma_50 = df["close"].rolling(50).mean()
    df["trend_regime"] = np.where(
        sma_50.isna(),
        None,
        np.where(
            (df["close"] > sma_50) & (sma_20 > sma_50),
            "Uptrend",
            np.where((df["close"] < sma_50) & (sma_20 < sma_50), "Downtrend", "Sideways"),
        ),
    )

    # --- 6. Calendar Variables ---
    df["day_of_week_num"] = df["date"].dt.dayofweek
    df["month"] = df["date"].dt.month

    # Month-end indicator: last observed trading day in each (year, month)
    ym = df["date"].dt.to_period("M")
    df["is_month_end"] = df["date"] == df.groupby(ym)["date"].transform("max")

    # Expiry week indicator: week (Mon-Thu/Fri) containing the last Thursday of the month
    last_day_of_month = df["date"] + pd.offsets.MonthEnd(0)
    # Offset back to Thursday (weekday == 3)
    days_back_to_thu = (last_day_of_month.dt.weekday - 3) % 7
    last_thursday = last_day_of_month - pd.to_timedelta(days_back_to_thu, unit="D")
    expiry_week_start = last_thursday - pd.to_timedelta(last_thursday.dt.weekday, unit="D")
    df["is_expiry_week"] = (df["date"] >= expiry_week_start) & (df["date"] <= last_thursday)

    out_path = os.path.join(DATA_DIR, "master_daily_research.csv")
    df.to_csv(out_path, index=False)

    # Validation & summary metadata
    validation = {
        "rows": len(df),
        "columns": len(df.columns),
        "start_date": str(df["date"].min().date()),
        "end_date": str(df["date"].max().date()),
        "duplicate_dates": int(df["date"].duplicated().sum()),
        "is_monotonic_date": bool(df["date"].is_monotonic_increasing),
        "output_file": out_path,
    }
    return df, validation


if __name__ == "__main__":
    master_df, val_info = build_master_dataset()
    print("Master Daily Research Dataset built successfully:")
    print(json.dumps(val_info, indent=2))
