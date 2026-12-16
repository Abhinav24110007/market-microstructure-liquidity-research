# Data Acquisition Documentation & Quality Report

**Project:** Market Microstructure & Liquidity Research: A Quantitative Study of Trading Costs, Liquidity, and Execution Quality  
**Pipeline Script:** [acquire_data.py](file:///c:/Users/sanje/OneDrive/Document/Market%20Microstructure%20%26%20Liquidity%20Research/acquire_data.py)  
**Data Directory:** `data/`

---

## 1. Dataset Inventory & Preprocessing Documentation

### 1.1 NIFTY 50 Index (`data/nifty50_daily.csv`)
- **Source:** Yahoo Finance (`^NSEI`)
- **Date Range Available:** `2020-01-01` to `2026-12-15`
- **Frequency:** Daily (trading days)
- **Variables:** `date`, `adj_close`, `close`, `high`, `low`, `open`, `volume`
- **Missing Values:** 0 missing values in `close` or other OHLCV columns.
- **Preprocessing Steps:** Flattened MultiIndex columns, standardized column names to `snake_case`, parsed `date` as timezone-naive `datetime64`, sorted chronologically, checked and removed duplicates (0 found), verified non-null `close` prices.

### 1.2 India VIX (`data/india_vix_daily.csv`)
- **Source:** Yahoo Finance (`^INDIAVIX`)
- **Date Range Available:** `2020-01-02` to `2026-12-15`
- **Frequency:** Daily (trading days)
- **Variables:** `date`, `adj_close`, `close`, `high`, `low`, `open`, `volume`
- **Missing Values:** 0 missing values. (Note: `volume` is 0 for index-level volatility series.)
- **Preprocessing Steps:** Same standardized OHLCV pipeline as NIFTY 50: flattened headers, `snake_case` naming, timezone-naive `date`, chronological sort, deduplication (0 found).

### 1.3 NSE Equity Bhavcopy (`data/nse_bhavcopy_daily.csv`)
- **Source:** National Stock Exchange (NSE) India Public Archives (UDiFF format: `BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip`)
- **Date Range Available:** Configurable via `BHAVCOPY_START_DATE` / `BHAVCOPY_END_DATE` or `--bhavcopy-start` / `--bhavcopy-end` CLI flags. Current merged dataset covers `2024-12-02` to `2024-12-13` (10/10 expected trading days).
- **Frequency:** Daily (cross-sectional equity panel)
- **Variables:** 35 columns (34 standardized UDiFF Bhavcopy columns plus parsed `date`), including `date`, `tckrsymb`, `sctysrs`, `opnpric`, `hghpric`, `lwpric`, `clspric`, `ttltradgvol`, `ttltrfval`, `ttlnboftxsexctd`.
- **Missing Values & Missing Trading Days:** 0 missing trading days in `2024-12-02` to `2024-12-13` (10/10 trading days downloaded; any unavailable dates are logged with HTTP/error reason). Raw archive fields such as `xprydt` and `strkpric` are null for cash-market equities (`EQ` series) by design.
- **Preprocessing Steps:** Downloaded daily ZIP archives for trading days in the configured range, extracted CSVs, standardized column names to lowercase, parsed `traddt` as timezone-naive `date`, filtered to standard equity series (`EQ`), dropped rows missing `tckrsymb` or `clspric`, sorted by `["date", "tckrsymb"]`, and deduplicated (0 duplicates removed).

### 1.4 NSE Trading Calendar (`data/nse_trading_calendar.csv`)
- **Source:** Derived from observed NIFTY 50 (`^NSEI`) trading dates against standard Monday–Friday business days.
- **Date Range Available:** `2020-01-01` to `2026-12-15`
- **Frequency:** Daily (weekdays)
- **Variables:** `date`, `is_trading_day`, `day_of_week`
- **Missing Values:** 0 missing values.
- **Preprocessing Steps:** Generated complete business-day index (`freq="B"`), flagged observed NIFTY 50 trading dates as `True` and non-trading weekdays (market holidays) as `False`.

### 1.5 Excluded Dataset: GIFT Nifty
- **Status:** **Excluded**
- **Reason for Exclusion:** GIFT Nifty (formerly SGX Nifty, traded on NSE IX) does not have a free, reliable, continuous public historical daily feed on Yahoo Finance or NSE public CSV archives. Including it would require a paid commercial data vendor or fragile web scraping. Since overnight gap risk can be proxied directly from NIFTY 50 `open` vs. prior `close` in `nifty50_daily.csv`, GIFT Nifty is excluded to maintain data reproducibility.

---

## 2. Concise Data Dictionary

| Dataset | Variable | Type | Description |
| :--- | :--- | :--- | :--- |
| **NIFTY 50 / India VIX** | `date` | `datetime64` | Trading date (YYYY-MM-DD, timezone-naive) |
| **NIFTY 50 / India VIX** | `open` | `float64` | Daily opening index/VIX level |
| **NIFTY 50 / India VIX** | `high` | `float64` | Intraday highest level |
| **NIFTY 50 / India VIX** | `low` | `float64` | Intraday lowest level |
| **NIFTY 50 / India VIX** | `close` | `float64` | Daily closing level |
| **NIFTY 50 / India VIX** | `adj_close` | `float64` | Adjusted closing level |
| **NIFTY 50 / India VIX** | `volume` | `int64` | Daily traded volume (0 for India VIX) |
| **NSE Trading Calendar** | `date` | `datetime64` | Weekday calendar date |
| **NSE Trading Calendar** | `is_trading_day` | `bool` | `True` if NSE was open, `False` if holiday |
| **NSE Trading Calendar** | `day_of_week` | `string` | Day name (Monday–Friday) |
| **NSE Bhavcopy (Daily EQ)** | `date` | `datetime64` | Trading date (YYYY-MM-DD, timezone-naive) |
| **NSE Bhavcopy (Daily EQ)** | `tckrsymb` | `string` | NSE ticker symbol |
| **NSE Bhavcopy (Daily EQ)** | `sctysrs` | `string` | Security series (`EQ` for standard equity) |
| **NSE Bhavcopy (Daily EQ)** | `opnpric`, `hghpric`, `lwpric`, `clspric` | `float64` | Daily Open, High, Low, Close prices (INR) |
| **NSE Bhavcopy (Daily EQ)** | `ttltradgvol` | `int64` | Total traded share volume |
| **NSE Bhavcopy (Daily EQ)** | `ttltrfval` | `float64` | Total traded turnover (INR) |
| **NSE Bhavcopy (Daily EQ)** | `ttlnboftxsexctd` | `int64` | Total number of executed trades |

---

## 3. Data Quality Report

| Dataset | Observations | Missing Values | Duplicate Rows | Date Coverage |
| :--- | :---: | :---: | :---: | :--- |
| **NIFTY 50 Index** | 1,720 | 0 | 0 | `2020-01-01` to `2026-12-15` |
| **India VIX** | 1,703 | 0 | 0 | `2020-01-02` to `2026-12-15` |
| **NSE Trading Calendar** | 1,815 weekdays (1,719 trading, 96 holidays) | 0 | 0 | `2020-01-01` to `2026-12-15` |
| **NSE Bhavcopy (Daily EQ)** | 19,669 rows (1,992 symbols) | 0 in core OHLCV | 0 | `2024-12-02` to `2024-12-13` (10/10 trading days, 0 missing) |

All datasets passed schema validation, chronological sorting, and deduplication checks, and are saved in `data/` ready for downstream microstructure research.
