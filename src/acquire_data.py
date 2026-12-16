"""
Data Acquisition & Cleaning Pipeline
Project: Market Microstructure & Liquidity Research

Acquires, validates, cleans, and saves raw-to-clean datasets for:
1. NIFTY 50 Index (^NSEI)
2. India VIX (^INDIAVIX)
3. NSE Equity Bhavcopy (configurable date-range downloader & merger)
4. NSE Trading Calendar (derived from observed NIFTY 50 trading days)

Note: No feature engineering, spread/liquidity estimation, or statistical analysis
is performed here.
"""

import os
import io
import zipfile
import argparse
from datetime import datetime
import pandas as pd
import numpy as np
import yfinance as yf
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(DATA_DIR, exist_ok=True)

START_DATE = "2020-01-01"
END_DATE = "2026-12-16"
BHAVCOPY_START_DATE = "2024-12-02"
BHAVCOPY_END_DATE = "2024-12-13"


def clean_ohlcv_df(df: pd.DataFrame, name: str) -> tuple[pd.DataFrame, dict]:
    """Validate, standardize, sort, deduplicate, and clean an OHLCV DataFrame."""
    stats = {"dataset": name}
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [col[0] for col in df.columns]

    df = df.reset_index()
    # Standardize column names to snake_case
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

    if "date" not in df.columns and "index" in df.columns:
        df = df.rename(columns={"index": "date"})

    stats["raw_rows"] = len(df)
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)

    # Sort chronologically
    df = df.sort_values("date").reset_index(drop=True)

    # Remove duplicate dates
    dup_count = int(df.duplicated(subset=["date"]).sum())
    stats["duplicates_removed"] = dup_count
    df = df.drop_duplicates(subset=["date"], keep="first").reset_index(drop=True)

    # Record missing values before cleaning
    missing_before = df.isna().sum().to_dict()
    stats["missing_before"] = {k: int(v) for k, v in missing_before.items() if v > 0}

    # Drop rows where core price (close) is missing
    df = df.dropna(subset=["close"]).reset_index(drop=True)

    # For VIX or indices where volume may be 0 or NaN, keep rows but document
    missing_after = df.isna().sum().to_dict()
    stats["missing_after"] = {k: int(v) for k, v in missing_after.items() if v > 0}
    stats["clean_rows"] = len(df)
    stats["start_date"] = str(df["date"].min().date()) if len(df) > 0 else None
    stats["end_date"] = str(df["date"].max().date()) if len(df) > 0 else None

    return df, stats


def fetch_yfinance_data(ticker: str, name: str, filename: str) -> tuple[pd.DataFrame, dict]:
    """Download historical daily data from Yahoo Finance and clean it."""
    print(f"Downloading {name} ({ticker})...")
    raw_df = yf.download(ticker, start=START_DATE, end=END_DATE, progress=False, auto_adjust=False)
    clean_df, stats = clean_ohlcv_df(raw_df, name)
    out_path = os.path.join(DATA_DIR, filename)
    clean_df.to_csv(out_path, index=False)
    print(f"Saved {name}: {stats['clean_rows']} rows -> {out_path}")
    return clean_df, stats


def fetch_nse_bhavcopy_range(
    start_date: str,
    end_date: str,
    cal_df: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict]:
    """
    Download NSE Equity Bhavcopy (UDiFF format) for a user-specified date range,
    merge into one cleaned dataset, and document any missing trading days.
    """
    start_dt = pd.to_datetime(start_date)
    end_dt = pd.to_datetime(end_date)

    if cal_df is not None and "date" in cal_df.columns and "is_trading_day" in cal_df.columns:
        mask = (cal_df["date"] >= start_dt) & (cal_df["date"] <= end_dt) & (cal_df["is_trading_day"])
        target_dates = cal_df.loc[mask, "date"].sort_values().tolist()
    else:
        target_dates = pd.date_range(start=start_dt, end=end_dt, freq="B").tolist()

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "*/*",
    }

    frames = []
    downloaded_dates = []
    missing_days = []

    print(f"Downloading NSE Equity Bhavcopy from {start_date} to {end_date} ({len(target_dates)} trading days)...")
    for dt in target_dates:
        ymd = dt.strftime("%Y%m%d")
        date_str = dt.strftime("%Y-%m-%d")
        url = f"https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{ymd}_F_0000.csv.zip"
        try:
            resp = requests.get(url, headers=headers, timeout=15)
            if resp.status_code == 200:
                with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
                    csv_names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
                    if not csv_names:
                        missing_days.append({"date": date_str, "reason": "empty_zip"})
                        continue
                    with zf.open(csv_names[0]) as csv_file:
                        day_df = pd.read_csv(csv_file, low_memory=False)
                day_df.columns = [c.strip().lower() for c in day_df.columns]
                if "traddt" in day_df.columns:
                    day_df["date"] = pd.to_datetime(day_df["traddt"]).dt.tz_localize(None)
                else:
                    day_df["date"] = dt
                frames.append(day_df)
                downloaded_dates.append(date_str)
            else:
                missing_days.append({"date": date_str, "reason": f"http_{resp.status_code}"})
        except Exception as exc:
            missing_days.append({"date": date_str, "reason": str(exc)})

    if not frames:
        stats = {
            "dataset": "NSE Equity Bhavcopy",
            "start_date": start_date,
            "end_date": end_date,
            "expected_trading_days": len(target_dates),
            "downloaded_days": 0,
            "missing_trading_days": missing_days,
            "clean_rows": 0,
        }
        return pd.DataFrame(), stats

    merged_df = pd.concat(frames, ignore_index=True)
    raw_rows = len(merged_df)

    # Retain standard equity series (EQ) if series column is present
    if "sctysrs" in merged_df.columns:
        merged_df = merged_df[merged_df["sctysrs"].astype(str).str.strip().str.upper() == "EQ"].copy()

    # Drop rows missing ticker symbol or closing price
    required_cols = [c for c in ["tckrsymb", "clspric"] if c in merged_df.columns]
    if required_cols:
        merged_df = merged_df.dropna(subset=required_cols)

    sort_cols = [c for c in ["date", "tckrsymb"] if c in merged_df.columns]
    if sort_cols:
        merged_df = merged_df.sort_values(sort_cols).reset_index(drop=True)
        dup_count = int(merged_df.duplicated(subset=sort_cols).sum())
        merged_df = merged_df.drop_duplicates(subset=sort_cols, keep="first").reset_index(drop=True)
    else:
        dup_count = 0

    out_path = os.path.join(DATA_DIR, "nse_bhavcopy_daily.csv")
    merged_df.to_csv(out_path, index=False)

    stats = {
        "dataset": "NSE Equity Bhavcopy",
        "start_date": start_date,
        "end_date": end_date,
        "expected_trading_days": len(target_dates),
        "downloaded_days": len(downloaded_dates),
        "missing_trading_days": missing_days,
        "raw_rows": raw_rows,
        "duplicates_removed": dup_count,
        "clean_rows": len(merged_df),
        "unique_symbols": int(merged_df["tckrsymb"].nunique()) if "tckrsymb" in merged_df.columns else None,
        "file": out_path,
    }
    print(
        f"Saved NSE Equity Bhavcopy: {stats['clean_rows']} EQ rows across "
        f"{stats['downloaded_days']}/{stats['expected_trading_days']} trading days -> {out_path}"
    )
    return merged_df, stats


def build_trading_calendar(nifty_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Derive NSE trading calendar and implied market holidays from NIFTY 50 dates."""
    trading_dates = pd.Series(nifty_df["date"].unique()).sort_values().reset_index(drop=True)
    all_weekdays = pd.date_range(start=trading_dates.min(), end=trading_dates.max(), freq="B")
    holiday_dates = sorted(set(all_weekdays) - set(trading_dates))

    cal_df = pd.DataFrame({
        "date": all_weekdays,
        "is_trading_day": all_weekdays.isin(set(trading_dates)),
    })
    cal_df["day_of_week"] = cal_df["date"].dt.day_name()
    out_path = os.path.join(DATA_DIR, "nse_trading_calendar.csv")
    cal_df.to_csv(out_path, index=False)

    stats = {
        "dataset": "NSE Trading Calendar",
        "total_weekdays": len(cal_df),
        "trading_days": int(cal_df["is_trading_day"].sum()),
        "implied_holidays": len(holiday_dates),
        "start_date": str(cal_df["date"].min().date()),
        "end_date": str(cal_df["date"].max().date()),
    }
    print(f"Saved NSE Trading Calendar: {stats['trading_days']} trading days, {stats['implied_holidays']} holidays.")
    return cal_df, stats


def main():
    parser = argparse.ArgumentParser(description="Market Microstructure Data Acquisition Pipeline")
    parser.add_argument("--bhavcopy-start", default=BHAVCOPY_START_DATE, help="Bhavcopy start date (YYYY-MM-DD)")
    parser.add_argument("--bhavcopy-end", default=BHAVCOPY_END_DATE, help="Bhavcopy end date (YYYY-MM-DD)")
    args = parser.parse_args()

    nifty_df, nifty_stats = fetch_yfinance_data("^NSEI", "NIFTY 50 Index", "nifty50_daily.csv")
    vix_df, vix_stats = fetch_yfinance_data("^INDIAVIX", "India VIX", "india_vix_daily.csv")
    cal_df, cal_stats = build_trading_calendar(nifty_df)
    _, bhav_stats = fetch_nse_bhavcopy_range(args.bhavcopy_start, args.bhavcopy_end, cal_df=cal_df)

    print("\n--- Pipeline Summary ---")
    print("NIFTY 50:", nifty_stats)
    print("India VIX:", vix_stats)
    print("Calendar:", cal_stats)
    print("Bhavcopy:", bhav_stats)


if __name__ == "__main__":
    main()
