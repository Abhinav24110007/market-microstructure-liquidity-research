# Research Specification: Market Microstructure & Liquidity Research

**Title:** Market Microstructure & Liquidity Research: A Quantitative Study of Trading Costs, Liquidity, and Execution Quality  
**Document Type:** Quantitative Research Planning Specification  
**Target Audience:** Quantitative Trading & Quantitative Research Internship Applications (Market Making, Proprietary Trading, High-Frequency & Systematic Execution)

---

## 1. Project Objective

### 1.1 Purpose of the Study
This study aims to empirically investigate the determinants of trading costs, liquidity dynamics, and execution quality in Indian equity markets using publicly available daily and index-level market data. Specifically, the project models how observable market state variables—such as realized volatility, implied volatility, trading volume, turnover, and price range—affect effective bid-ask spreads, slippage, and order-type trade-offs across different market regimes and asset liquidity tiers.

### 1.2 Relevance to Quantitative Trading Firms
For market-making and proprietary trading firms (e.g., IMC, Optiver, Flow Traders, SIG, Da Vinci, Graviton, Quadeye), profitability depends not only on alpha generation or pricing accuracy, but on **execution quality** and **transaction cost management**:
- **Edge Preservation:** In competitive electronic markets, gross alpha is often comparable in magnitude to transaction costs. A 2–5 bps error in estimating slippage or spread costs can turn a positive-expectancy strategy into a net loser.
- **Inventory & Risk Management:** Liquidity determines how quickly and cheaply a market maker can hedge or unwind inventory, particularly during volatility spikes when liquidity evaporates.
- **Order-Type Selection:** Deciding when to cross the spread (marketable/aggressive orders) versus when to rest passively (limit orders) requires quantifying the trade-off between immediate execution certainty (paying the spread + impact) and adverse selection / non-execution risk.

---

## 2. Background

### 2.1 Market Microstructure
Market microstructure is the study of the process and outcomes of exchanging assets under explicit trading rules. It examines how price formation occurs, how order flow translates into prices, and how market design (tick sizes, auction mechanisms, continuous trading) shapes transaction costs and liquidity.

### 2.2 Liquidity
Liquidity is the ability to transact a significant quantity of an asset quickly, with minimal price impact and low transaction costs. It is multi-dimensional, encompassing:
- **Tightness:** The cost of turning around a position over a short period (closely tied to the bid-ask spread).
- **Depth:** The volume of orders available at or near the best bid and ask prices.
- **Resiliency:** The speed with which prices recover from a temporary liquidity shock or large order imbalance.

### 2.3 Bid-Ask Spread
The bid-ask spread is the difference between the lowest price a seller is willing to accept (ask) and the highest price a buyer is willing to pay (bid). It represents the immediate cost of demanding liquidity via a market order and compensates liquidity providers for order-processing costs, inventory holding risk, and adverse selection.

### 2.4 Market Impact
Market impact is the degree to which a market participant's own order moves the asset's price against them. It consists of:
- **Temporary Impact:** Short-term price pressure caused by liquidity consumption that reverts as new limit orders replenish the book.
- **Permanent Impact:** Informationally driven price adjustment reflecting the market's inference that the trade carries fundamental information.

### 2.5 Execution Quality
Execution quality measures how favorably an order is filled relative to a benchmark (e.g., arrival price, VWAP, or mid-price). Key metrics include **implementation shortfall** (difference between decision price and final execution price), **effective spread**, and **slippage** (difference between expected and realized execution price).

### 2.6 Realized Volatility
Realized volatility is the empirical standard deviation of asset returns over a specified lookback window. Unlike implied volatility (which is forward-looking), realized volatility captures actual historical price dispersion and is a primary driver of inventory risk for market makers.

### 2.7 Adverse Selection
Adverse selection occurs when a liquidity provider trades with an informed counterparty who possesses superior information about the asset's future value. When informed order flow arrives, passive limit orders are disproportionately filled right before the price moves against the maker, resulting in systematic losses.

### 2.8 Why These Topics Matter for Quantitative Trading
Quantitative trading firms operate at the intersection of statistical pricing and execution. Understanding microstructure allows quants to:
1. Calibrate realistic transaction cost models (TCAs) for backtesting and live trading.
2. Adjust quoting widths dynamically in response to volatility and order-flow toxicity.
3. Optimize execution algorithms (e.g., TWAP, VWAP, Implementation Shortfall) by balancing market impact against timing risk.

---

## 3. Research Questions

1. **RQ1 (Spreads & Execution Costs):** How do estimated bid-ask spreads affect total effective execution costs across large-cap, mid-cap, and small-cap equities?
2. **RQ2 (Volatility & Execution Quality):** How does realized and implied volatility (India VIX) affect execution quality, specifically estimated slippage and spread widening?
3. **RQ3 (Liquidity & Trading Performance):** How does cross-sectional and time-series variation in liquidity (turnover, Amihud illiquidity) affect estimated trading costs and net strategy performance?
4. **RQ4 (Order-Type Selection):** Under what market conditions (volatility, spread width, volume) are aggressive market orders preferable to passive limit orders when accounting for non-execution risk and adverse selection?
5. **RQ5 (Trade Size & Market Impact):** How does order size relative to average daily volume (ADV) influence non-linear market impact and total execution cost?
6. **RQ6 (Market Regimes):** How do execution characteristics—spreads, illiquidity, and volatility sensitivity—shift across distinct market regimes (low-volatility/calm, high-volatility/stress, and expiry/event days)?

---

## 4. Hypotheses

Each research question is paired with a formal, testable statistical hypothesis:

- **H1 (Spread–Cost Relationship):** Wider estimated bid-ask spreads are positively associated with higher total effective execution costs, with the effect size being significantly larger for mid-cap and small-cap stocks than for Nifty 50 constituents.
- **H2 (Volatility–Slippage Relationship):** Higher realized volatility and elevated India VIX levels significantly increase estimated slippage and widen effective spreads, exhibiting a positive, convex relationship during market stress.
- **H3 (Liquidity–Slippage Relationship):** Higher stock-level liquidity (higher turnover, lower Amihud illiquidity ratio) significantly reduces estimated slippage and lowers the variance of execution costs.
- **H4 (Order-Type Trade-Off):** In low-volatility, tight-spread regimes, passive limit orders outperform market orders on a cost-adjusted basis; however, in high-volatility regimes, the combined cost of adverse selection and non-execution risk causes market orders to outperform passive orders for urgent execution.
- **H5 (Size–Impact Concavity):** Estimated market impact increases sub-linearly (concavely, approximately proportional to the square root of participation rate $\sqrt{Q / V}$) with relative trade size, and the impact coefficient is significantly higher for illiquid stocks.
- **H6 (Regime Shifts):** Execution costs, spread estimators, and illiquidity ratios exhibit statistically significant structural shifts across volatility regimes, with high-VIX regimes showing both higher mean execution costs and heavier right-tail cost distributions.

---

## 5. Required Data

Because full Level-2/Level-3 order-book data (tick-by-tick quotes and depth) is not publicly available for free, this study relies on high-quality, publicly available daily and index-level datasets from Indian markets.

| Dataset | Purpose | Frequency | Key Variables | Expected Source |
| :--- | :--- | :--- | :--- | :--- |
| **NSE Equity Bhavcopy** | Core equity price, volume, and turnover data for cross-sectional and time-series microstructure estimation | Daily | Symbol, Series (EQ), Open, High, Low, Close, Last, Prev Close, Total Traded Qty, Total Traded Value (Turnover), Total Trades | National Stock Exchange (NSE) India public archives |
| **NSE Index Data** | Market benchmark returns, market-cap tier classification (Nifty 50, Nifty Midcap 150, Nifty Smallcap 250) | Daily | Index Open, High, Low, Close, Volume, Turnover | NSE India / Yahoo Finance |
| **India VIX** | Forward-looking implied volatility proxy for market-wide uncertainty and regime classification | Daily | VIX Open, High, Low, Close | NSE India / Yahoo Finance |
| **GIFT Nifty** *(Optional/Supplemental)* | Overnight global sentiment and gap-risk proxy | Daily | Overnight Open/Close, Gap Return | NSE IX / Public financial data feeds |
| **NSE Trading Calendar / Holidays** | Aligning trading days, identifying expiry days (monthly F&O expiry), and controlling for calendar anomalies | Event / Calendar | Trading dates, Holiday dates, F&O expiry dates | NSE India |

### 5.1 Observable vs. Estimated Quantities
- **Directly Observable:** Open, High, Low, Close prices; daily traded volume; daily turnover; number of trades; index returns; India VIX; calendar/expiry dates.
- **Requires Estimation (Proxy-Based):**
  - *Bid-Ask Spread:* Estimated from daily OHLC prices using established microstructure estimators (e.g., Corwin-Schultz high-low spread, Roll's serial covariance estimator, Abdi-Ranaldo close-high-low estimator).
  - *Market Impact & Slippage:* Estimated using square-root impact models calibrated to daily volatility, turnover, and Amihud illiquidity.
  - *Adverse Selection / Toxicity:* Proxied using return reversals, overnight-to-intraday return ratios, and volume-volatility imbalances.
  - *Limit vs. Market Order Performance:* Simulated using daily high-low range fill probabilities and next-day close/open adverse selection penalties.

---

## 6. Variables

### 6.1 Raw Variables
- $O_{i,t}, H_{i,t}, L_{i,t}, C_{i,t}$: Daily Open, High, Low, and Close prices for stock $i$ on day $t$.
- $V_{i,t}$: Daily traded share volume.
- $TV_{i,t}$: Daily traded value (turnover in INR).
- $N_{i,t}$: Daily number of trades.
- $VIX_t$: Daily closing level of India VIX.
- $I_t$: Daily closing level of benchmark index (e.g., Nifty 50).

### 6.2 Derived Variables
- **Log Return:** $r_{i,t} = \ln(C_{i,t} / C_{i,t-1})$
- **Overnight Return:** $r^{on}_{i,t} = \ln(O_{i,t} / C_{i,t-1})$
- **Intraday Range:** $R_{i,t} = \ln(H_{i,t} / L_{i,t})$
- **Average Trade Size:** $ATS_{i,t} = TV_{i,t} / N_{i,t}$
- **Amihud Illiquidity Ratio:** $ILLIQ_{i,t} = \frac{|r_{i,t}|}{TV_{i,t}}$ (scaled by $10^6$ or $10^9$)
- **Parkinson Volatility:** $\sigma^{Park}_{i,t} = \sqrt{\frac{1}{4 \ln 2} \left(\ln \frac{H_{i,t}}{L_{i,t}}\right)^2}$
- **Rolling Realized Volatility:** $\sigma^{RV}_{i,t}$ (20-day rolling standard deviation of $r_{i,t}$, annualized)
- **Corwin-Schultz Spread Estimator ($S^{CS}_{i,t}$):** Derived from 2-day high-low price ratios.
- **Abdi-Ranaldo Spread Estimator ($S^{AR}_{i,t}$):** Derived from close, high, and low mid-range prices.
- **Participation Rate:** $\text{POV}_{i,t} = Q / V_{i,t}$ (for hypothetical order size $Q$).

### 6.3 Predictor Variables (Independent)
- Realized volatility ($\sigma^{RV}_{i,t}$) and Parkinson volatility ($\sigma^{Park}_{i,t}$)
- India VIX ($VIX_t$) and VIX regime indicator (Low / Medium / High)
- Liquidity metrics ($TV_{i,t}$, $ILLIQ_{i,t}$, $ATS_{i,t}$)
- Market-cap tier (Large-Cap / Mid-Cap / Small-Cap)
- Relative order size ($\text{POV}_{i,t}$)
- Calendar/event indicators (F&O expiry day, day-of-week)

### 6.4 Response Variables (Dependent)
- Estimated effective bid-ask spread ($S^{CS}_{i,t}$, $S^{AR}_{i,t}$)
- Estimated total execution cost / implementation shortfall (in bps)
- Estimated market impact cost (in bps)
- Simulated passive vs. aggressive order cost differential ($\Delta \text{Cost}_{limit - market}$)

---

## 7. Research Methodology

### 7.1 Data Cleaning
- Filter NSE Bhavcopy to retain only standard equity series (`EQ`).
- Remove corporate action distortions (splits, bonuses) or adjust prices using total return / adjusted close factors where applicable.
- Exclude penny stocks, suspended stocks, and days with zero volume or missing OHLC values.
- Winsorize extreme outliers (e.g., at the 0.5% and 99.5% levels) in derived ratios like Amihud illiquidity to prevent single-day anomalies from skewing regressions.

### 7.2 Feature Engineering
- Compute rolling 20-day and 60-day realized volatility, average daily volume (ADV), and average daily turnover.
- Construct market-cap/liquidity terciles or index-based buckets (Nifty 50, Midcap 150, Smallcap 250).
- Define market regimes using India VIX percentiles (e.g., Calm: $<25\text{th}$ percentile; Normal: $25\text{th}–75\text{th}$; Stress: $>75\text{th}$ percentile).

### 7.3 Liquidity Estimation
- Use **Amihud Illiquidity ($ILLIQ$)** as the primary price-impact-per-rupee-traded measure.
- Supplement with **Turnover** ($TV_{i,t}$) and **Average Trade Size** ($ATS_{i,t}$) to capture trading activity and institutional vs. retail flow composition.

### 7.4 Spread Estimation
- Implement **Corwin-Schultz (2012)** high-low spread estimator, which separates the daily high-low range into a volatility component and a bid-ask spread component.
- Cross-validate with the **Abdi-Ranaldo (2017)** estimator (which uses close-to-mid-range covariances and is less sensitive to overnight jumps).

### 7.5 Volatility Estimation
- Compare close-to-close rolling realized volatility ($\sigma^{RV}$) against range-based **Parkinson** and **Garman-Klass** estimators, which are more statistically efficient using daily OHLC data.

### 7.6 Execution Cost Estimation
- Model total execution cost (in basis points) as:
  $$\text{Cost}_{i,t}(Q) = \frac{1}{2} S_{i,t} + Y \cdot \sigma_{i,t} \cdot \sqrt{\frac{Q}{V_{i,t}}}$$
  where $\frac{1}{2} S_{i,t}$ is the half-spread cost and $Y \cdot \sigma_{i,t} \cdot \sqrt{Q / V_{i,t}}$ is the square-root market impact component.

### 7.7 Statistical Analysis & Robustness Checks
- Estimate panel/cross-sectional regressions with Newey-West (HAC) standard errors to account for autocorrelation and heteroskedasticity.
- Conduct sub-period stability checks (e.g., pre- vs. post-COVID, or year-by-year) and alternative spread estimator checks (Corwin-Schultz vs. Abdi-Ranaldo).

---

## 8. Planned Experiments

### Experiment 1: Cross-Sectional Determinants of Bid-Ask Spreads
- **Motivation:** Quantify how spread costs vary across market-cap tiers and liquidity buckets.
- **Methodology:** Compute $S^{CS}$ and $S^{AR}$ across Nifty 50, Midcap 150, and Smallcap 250 stocks. Regress estimated spreads on log turnover, realized volatility, and price level.
- **Expected Outputs:** Summary table of mean/median spreads by tier; regression coefficient table; scatter/box plots of spread vs. turnover.

### Experiment 2: Volatility Regimes and Execution Cost Dynamics
- **Motivation:** Test whether execution costs spike non-linearly during high-volatility stress regimes.
- **Methodology:** Partition trading days into VIX regimes (Low, Normal, High). Compare distributions of estimated spreads, Amihud illiquidity, and modeled slippage across regimes.
- **Expected Outputs:** Regime-conditional distribution plots (violin/density plots); hypothesis test results for differences in means and medians.

### Experiment 3: Trade Size & Non-Linear Market Impact Simulation
- **Motivation:** Evaluate how execution costs scale with order size ($0.1\%, 0.5\%, 1\%, 5\%$ of ADV) across different liquidity tiers.
- **Methodology:** Apply the square-root impact model across varying participation rates ($\text{POV}$) and compute total implementation shortfall (half-spread + impact).
- **Expected Outputs:** Cost-vs-POV curves stratified by liquidity tier; marginal cost tables.

### Experiment 4: Passive Limit Order vs. Aggressive Market Order Trade-Off
- **Motivation:** Determine when resting a passive limit order is preferable to crossing the spread.
- **Methodology:** Simulate a daily execution decision:
  - *Market Order:* Guaranteed fill at $\text{Half-Spread} + \text{Impact}$.
  - *Limit Order:* Fills if the daily Low (for buys) or High (for sells) breaches a passive threshold; if unfilled, incurs a next-day close-to-close timing/drift penalty; if filled, incurs an adverse selection penalty proxied by subsequent return reversal.
- **Expected Outputs:** Break-even volatility/spread heatmap; win-rate and expected cost comparison across regimes.

### Experiment 5: Calendar & Expiry-Day Microstructure Effects
- **Motivation:** Examine whether F&O expiry days exhibit abnormal volume, compressed or widened spreads, and altered execution quality.
- **Methodology:** Compare expiry days against non-expiry days using matched-sample tests.
- **Expected Outputs:** Event-study table and bar charts comparing expiry vs. non-expiry liquidity and spread metrics.

---

## 9. Statistical Methods

To ensure rigor without overcomplicating the inference, the following statistical toolkit is recommended:

1. **Descriptive Statistics:** Report mean, median, standard deviation, interquartile range (IQR), skewness, and 95th/99th percentiles (crucial for tail-risk in execution costs).
2. **Confidence Intervals & Bootstrap Methods:** Use **block bootstrapping** (preserving time-series autocorrelation) to construct 95% confidence intervals for non-normal metrics like median spreads and cost differentials.
3. **Regression Analysis:**
   - **OLS / Panel Regression** with stock and time fixed effects to isolate within-stock vs. cross-sectional drivers.
   - **Newey-West (HAC) standard errors** to correct for serial correlation and heteroskedasticity in daily financial time series.
   - **Quantile Regression** to examine how volatility affects the *tail* (e.g., 90th percentile) of execution costs, not just the mean.
4. **Hypothesis Testing & Nonparametric Tests:**
   - **Welch's t-test** for mean comparisons under unequal variances.
   - **Mann-Whitney U test** and **Kruskal-Wallis test** for comparing skewed liquidity/spread distributions across regimes without normality assumptions.
   - **Kolmogorov-Smirnov (KS) test** to detect distributional shifts between calm and stress regimes.
5. **Correlation Analysis:** Use both **Pearson** (linear) and **Spearman rank** (monotonic, outlier-robust) correlations.
6. **Effect Size:** Report **Cohen's $d$** or **Cliff's delta** alongside $p$-values so that statistical significance in large sample sizes is distinguished from economic significance.

---

## 10. Expected Deliverables

1. **Research Paper (PDF / Markdown):** A formal, publication-style quantitative research paper structured with Abstract, Introduction, Literature/Background, Data & Methodology, Empirical Results, Robustness Checks, Limitations, and Conclusion.
2. **Figures:**
   - Time-series plot of India VIX vs. aggregate estimated market spread and Amihud illiquidity.
   - Box/violin plots of execution costs across Nifty 50, Midcap, and Smallcap tiers.
   - Market impact curves (Cost in bps vs. % of ADV) by liquidity bucket.
   - Regime-conditional heatmap of Limit vs. Market order expected cost.
3. **Tables:**
   - Summary statistics of raw and derived microstructure variables.
   - Panel regression results with $t$-statistics, $R^2$, and effect sizes.
   - Regime-comparison and hypothesis test summary tables.
4. **Statistical Summaries & Conclusions:** Clear, quantitative takeaways (e.g., *"A 1-standard-deviation increase in India VIX is associated with an X bps widening in estimated mid-cap spreads"*).
5. **Resume-Ready Project Description:** Concise, metric-driven bullet points tailored for quantitative trading/research internship applications (highlighting statistical modeling, microstructure proxies, and transaction cost analysis).

---

## 11. Limitations

1. **Absence of Level-2/Level-3 Order-Book Data:** Public daily OHLCV data lacks tick-by-tick best bid/offer (BBO), order book depth, and message-level order flow (cancellations, queue position).
   - *Mitigation:* Use theoretically grounded, peer-reviewed daily spread estimators (Corwin-Schultz, Abdi-Ranaldo) and Amihud illiquidity, which are standard in academic microstructure research when intraday quote data is unavailable.
2. **Proxy-Based Adverse Selection & Fill Probability:** Without intraday trade-and-quote (TAQ) data, limit order fill rates and adverse selection must be approximated using daily high-low ranges and subsequent close-to-close returns.
   - *Mitigation:* Explicitly frame these as *structural approximations* and test sensitivity across multiple passive threshold assumptions.
3. **Daily Aggregation:** Intraday U-shaped volume/volatility patterns (market open vs. close) cannot be directly observed.
   - *Mitigation:* Acknowledge that results represent *average daily execution characteristics* rather than intraday execution timing.

---

## 12. Project Scope

To maintain strict focus on **quantitative research and statistical analysis** rather than software engineering, the following are **intentionally excluded**:

- Web applications or interactive dashboards
- REST/GraphQL APIs or microservices
- Cloud deployment, Docker, or CI/CD pipelines
- Production databases (SQL/NoSQL) or distributed computing frameworks
- Enterprise software architecture or unnecessary object-oriented abstractions
- Live broker integration or automated order routing systems

All work will remain strictly confined to data acquisition, statistical estimation, hypothesis testing, visualization, and formal research documentation.
