"""
Quantitative Research Experiments & Statistical Analysis
Project: Market Microstructure & Liquidity Research

Executes Experiments 1-5, robustness checks, and sensitivity analysis on
data/master_daily_research.csv, saving publication-quality figures to figures/
and printing exact statistical outputs for reporting.
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "master_daily_research.csv")
FIG_DIR = os.path.join(BASE_DIR, "plots")
os.makedirs(FIG_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", context="paper", font_scale=1.1)
RNG = np.random.default_rng(42)


def bootstrap_diff_ci(a: np.ndarray, b: np.ndarray, stat_fn=np.median, n_boot: int = 2000, alpha: float = 0.05):
    """Bootstrap 95% CI for difference in location (stat_fn(a) - stat_fn(b))."""
    a = a[~np.isnan(a)]
    b = b[~np.isnan(b)]
    diffs = np.empty(n_boot)
    for i in range(n_boot):
        sa = RNG.choice(a, size=len(a), replace=True)
        sb = RNG.choice(b, size=len(b), replace=True)
        diffs[i] = stat_fn(sa) - stat_fn(sb)
    lo, hi = np.percentile(diffs, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(stat_fn(a) - stat_fn(b)), float(lo), float(hi)


def cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    na, nb = len(a), len(b)
    pooled_std = np.sqrt(((na - 1) * np.var(a, ddof=1) + (nb - 1) * np.var(b, ddof=1)) / (na + nb - 2))
    return float((np.mean(a) - np.mean(b)) / pooled_std) if pooled_std > 0 else 0.0


def rank_biserial_r(u_stat: float, n1: int, n2: int) -> float:
    return float(1.0 - (2.0 * u_stat) / (n1 * n2))


def run_exp1(df: pd.DataFrame) -> dict:
    """Experiment 1: Liquidity vs Trading Activity."""
    sub = df[["volume", "turnover_proxy", "rvol_20d", "amihud_illiquidity", "hl_range_pct", "vix_close"]].dropna()
    # Exclude zero-volume days for log-scale / Amihud sanity
    sub_nz = sub[sub["volume"] > 0].copy()

    pairs = [
        ("volume", "amihud_illiquidity"),
        ("turnover_proxy", "amihud_illiquidity"),
        ("rvol_20d", "hl_range_pct"),
        ("rvol_20d", "vix_close"),
        ("volume", "hl_range_pct"),
    ]
    corrs = {}
    for x, y in pairs:
        pr, pp = stats.pearsonr(sub_nz[x], sub_nz[y])
        sr, sp = stats.spearmanr(sub_nz[x], sub_nz[y])
        corrs[f"{x}_vs_{y}"] = {
            "n": len(sub_nz),
            "pearson_r": round(float(pr), 4),
            "pearson_p": float(pp),
            "spearman_rho": round(float(sr), 4),
            "spearman_p": float(sp),
        }

    # Figure 1: Liquidity vs Trading Activity
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    sns.scatterplot(
        data=sub_nz, x="rvol_20d", y="hl_range_pct", alpha=0.45, s=22, ax=axes[0], color="#1f77b4"
    )
    sns.regplot(
        data=sub_nz, x="rvol_20d", y="hl_range_pct", scatter=False, ax=axes[0], color="#d62728", line_kws={"lw": 1.8}
    )
    axes[0].set_title("Relative Volume (RVOL 20d) vs. HL Range Proxy")
    axes[0].set_xlabel("Relative Volume (20-day)")
    axes[0].set_ylabel("High-Low Range Proxy")

    sub_nz["log_turnover"] = np.log10(sub_nz["turnover_proxy"])
    sub_nz["log_amihud"] = np.log10(sub_nz["amihud_illiquidity"].replace(0, np.nan))
    sns.scatterplot(
        data=sub_nz.dropna(subset=["log_amihud"]),
        x="log_turnover", y="log_amihud", alpha=0.45, s=22, ax=axes[1], color="#2ca02c"
    )
    axes[1].set_title("Log10(Turnover Proxy) vs. Log10(Amihud Illiquidity)")
    axes[1].set_xlabel("Log10(Turnover Proxy)")
    axes[1].set_ylabel("Log10(Amihud Illiquidity)")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "exp1_liquidity_vs_activity.png"), dpi=300)
    plt.close()

    return {"correlations": corrs}


def run_exp2(df: pd.DataFrame) -> dict:
    """Experiment 2: Volatility Regimes vs Execution Quality Proxies."""
    sub = df.dropna(subset=["vol_regime"]).copy()
    hi = sub[sub["vol_regime"] == "High"]
    lo = sub[sub["vol_regime"] == "Low"]

    metrics = ["hl_range_pct", "corwin_schultz_spread", "abdi_ranaldo_spread", "amihud_illiquidity"]
    results = {"n_high": len(hi), "n_low": len(lo), "metrics": {}}

    for m in metrics:
        a = hi[m].dropna().values
        b = lo[m].dropna().values
        u_stat, u_p = stats.mannwhitneyu(a, b, alternative="two-sided")
        t_stat, t_p = stats.ttest_ind(a, b, equal_var=False)
        med_diff, ci_lo, ci_hi = bootstrap_diff_ci(a, b, stat_fn=np.median)
        results["metrics"][m] = {
            "high_mean": round(float(np.mean(a)), 6),
            "high_median": round(float(np.median(a)), 6),
            "low_mean": round(float(np.mean(b)), 6),
            "low_median": round(float(np.median(b)), 6),
            "median_diff_high_minus_low": round(med_diff, 6),
            "median_diff_95ci": [round(ci_lo, 6), round(ci_hi, 6)],
            "mann_whitney_u": float(u_stat),
            "mann_whitney_p": float(u_p),
            "welch_t": round(float(t_stat), 4),
            "welch_p": float(t_p),
            "cohens_d": round(cohens_d(a, b), 4),
            "rank_biserial_r": round(rank_biserial_r(u_stat, len(a), len(b)), 4),
        }

    # Figure 2: Volatility Regimes vs Execution Proxies
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.5))
    for ax, m, title in zip(
        axes,
        ["hl_range_pct", "corwin_schultz_spread", "abdi_ranaldo_spread"],
        ["HL Range Proxy", "Corwin-Schultz Proxy", "Abdi-Ranaldo Proxy"],
    ):
        sns.boxplot(data=sub, x="vol_regime", y=m, order=["Low", "High"], ax=ax, showfliers=False, palette="Set2")
        ax.set_title(f"{title} by VIX Regime")
        ax.set_xlabel("Volatility Regime")
        ax.set_ylabel(title)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "exp2_volatility_vs_execution.png"), dpi=300)
    plt.close()

    return results


def run_exp3(df: pd.DataFrame) -> dict:
    """Experiment 3: Market Regime Analysis (Uptrend / Downtrend / Sideways)."""
    sub = df.dropna(subset=["trend_regime"]).copy()
    regimes = ["Uptrend", "Sideways", "Downtrend"]
    metrics = ["rvol_20d", "rv_20d", "hl_range_pct", "abdi_ranaldo_spread", "amihud_illiquidity"]

    results = {"counts": sub["trend_regime"].value_counts().to_dict(), "metrics": {}}
    for m in metrics:
        groups = [sub.loc[sub["trend_regime"] == r, m].dropna().values for r in regimes]
        kw_stat, kw_p = stats.kruskal(*groups)
        n_total = sum(len(g) for g in groups)
        eps_sq = float((kw_stat - len(regimes) + 1) / (n_total - len(regimes))) if n_total > len(regimes) else 0.0
        results["metrics"][m] = {
            "medians": {r: round(float(np.median(g)), 6) for r, g in zip(regimes, groups)},
            "means": {r: round(float(np.mean(g)), 6) for r, g in zip(regimes, groups)},
            "kruskal_h": round(float(kw_stat), 4),
            "kruskal_p": float(kw_p),
            "epsilon_squared": round(eps_sq, 4),
        }

    # Figure 3: Market Regime Analysis
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.5))
    for ax, m, title in zip(
        axes,
        ["rv_20d", "rvol_20d", "hl_range_pct"],
        ["Realized Vol (20d)", "Relative Volume (20d)", "HL Range Proxy"],
    ):
        sns.boxplot(data=sub, x="trend_regime", y=m, order=regimes, ax=ax, showfliers=False, palette="viridis")
        ax.set_title(f"{title} by Trend Regime")
        ax.set_xlabel("Market Trend Regime")
        ax.set_ylabel(title)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "exp3_market_regimes.png"), dpi=300)
    plt.close()

    return results


def run_exp4(df: pd.DataFrame) -> dict:
    """Experiment 4: Trade Size Proxy Analysis across Turnover Quantiles."""
    sub = df[df["turnover_proxy"] > 0].dropna(subset=["turnover_proxy", "hl_range_pct", "amihud_illiquidity"]).copy()
    sub["turnover_quartile"] = pd.qcut(sub["turnover_proxy"], q=4, labels=["Q1 (Lowest)", "Q2", "Q3", "Q4 (Highest)"])

    metrics = ["hl_range_pct", "corwin_schultz_spread", "abdi_ranaldo_spread", "amihud_illiquidity"]
    results = {"n": len(sub), "quartiles": {}}

    for m in metrics:
        groups = [sub.loc[sub["turnover_quartile"] == q, m].dropna().values for q in ["Q1 (Lowest)", "Q2", "Q3", "Q4 (Highest)"]]
        kw_stat, kw_p = stats.kruskal(*groups)
        results["quartiles"][m] = {
            "medians": {q: round(float(np.median(g)), 6) for q, g in zip(["Q1 (Lowest)", "Q2", "Q3", "Q4 (Highest)"], groups)},
            "kruskal_h": round(float(kw_stat), 4),
            "kruskal_p": float(kw_p),
        }

    # Figure 4: Execution Proxies across Turnover Quartiles
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    sns.boxplot(data=sub, x="turnover_quartile", y="hl_range_pct", ax=axes[0], showfliers=False, palette="Blues")
    axes[0].set_title("HL Range Proxy by Turnover Proxy Quartile")
    axes[0].set_xlabel("Turnover Proxy Quartile")
    axes[0].set_ylabel("HL Range Proxy")

    sns.boxplot(data=sub, x="turnover_quartile", y="amihud_illiquidity", ax=axes[1], showfliers=False, palette="Greens")
    axes[1].set_title("Amihud Illiquidity by Turnover Proxy Quartile")
    axes[1].set_xlabel("Turnover Proxy Quartile")
    axes[1].set_ylabel("Amihud Illiquidity")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "exp4_trade_size_quartiles.png"), dpi=300)
    plt.close()

    return results


def run_exp5(df: pd.DataFrame) -> dict:
    """Experiment 5: Calendar Effects (Day-of-Week, Month-End, Expiry Week)."""
    sub = df.dropna(subset=["day_of_week_num", "rvol_20d", "hl_range_pct"]).copy()
    dow_groups = [sub.loc[sub["day_of_week_num"] == d, "rvol_20d"].dropna().values for d in range(5)]
    kw_dow_rvol, p_dow_rvol = stats.kruskal(*dow_groups)

    dow_hl_groups = [sub.loc[sub["day_of_week_num"] == d, "hl_range_pct"].dropna().values for d in range(5)]
    kw_dow_hl, p_dow_hl = stats.kruskal(*dow_hl_groups)

    # Month-end vs non-month-end
    me_yes = sub[sub["is_month_end"] == True]
    me_no = sub[sub["is_month_end"] == False]
    u_me_rvol, p_me_rvol = stats.mannwhitneyu(me_yes["rvol_20d"], me_no["rvol_20d"], alternative="two-sided")
    u_me_hl, p_me_hl = stats.mannwhitneyu(me_yes["hl_range_pct"], me_no["hl_range_pct"], alternative="two-sided")

    # Expiry week vs non-expiry week
    ex_yes = sub[sub["is_expiry_week"] == True]
    ex_no = sub[sub["is_expiry_week"] == False]
    u_ex_rvol, p_ex_rvol = stats.mannwhitneyu(ex_yes["rvol_20d"], ex_no["rvol_20d"], alternative="two-sided")
    u_ex_hl, p_ex_hl = stats.mannwhitneyu(ex_yes["hl_range_pct"], ex_no["hl_range_pct"], alternative="two-sided")

    # Figure 5: Calendar Effects
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    dow_names = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    sub["dow_label"] = sub["day_of_week_num"].map(dict(enumerate(dow_names)))
    sns.boxplot(data=sub, x="dow_label", y="rvol_20d", order=dow_names, ax=axes[0], showfliers=False, palette="Pastel1")
    axes[0].set_title("Relative Volume (20d) by Day of Week")
    axes[0].set_xlabel("Day of Week")
    axes[0].set_ylabel("Relative Volume (20d)")

    sns.boxplot(data=sub, x="is_expiry_week", y="hl_range_pct", ax=axes[1], showfliers=False, palette="Set3")
    axes[1].set_title("HL Range Proxy: Expiry Week vs. Non-Expiry")
    axes[1].set_xlabel("Is Monthly Expiry Week")
    axes[1].set_ylabel("HL Range Proxy")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "exp5_calendar_effects.png"), dpi=300)
    plt.close()

    return {
        "day_of_week": {
            "rvol_medians": {dow_names[d]: round(float(np.median(g)), 4) for d, g in enumerate(dow_groups)},
            "rvol_kruskal_h": round(float(kw_dow_rvol), 4),
            "rvol_kruskal_p": float(p_dow_rvol),
            "hl_kruskal_h": round(float(kw_dow_hl), 4),
            "hl_kruskal_p": float(p_dow_hl),
        },
        "month_end": {
            "n_month_end": len(me_yes),
            "rvol_median_yes": round(float(me_yes["rvol_20d"].median()), 4),
            "rvol_median_no": round(float(me_no["rvol_20d"].median()), 4),
            "rvol_mw_p": float(p_me_rvol),
            "hl_median_yes": round(float(me_yes["hl_range_pct"].median()), 6),
            "hl_median_no": round(float(me_no["hl_range_pct"].median()), 6),
            "hl_mw_p": float(p_me_hl),
        },
        "expiry_week": {
            "n_expiry_week": len(ex_yes),
            "rvol_median_yes": round(float(ex_yes["rvol_20d"].median()), 4),
            "rvol_median_no": round(float(ex_no["rvol_20d"].median()), 4),
            "rvol_mw_p": float(p_ex_rvol),
            "hl_median_yes": round(float(ex_yes["hl_range_pct"].median()), 6),
            "hl_median_no": round(float(ex_no["hl_range_pct"].median()), 6),
            "hl_mw_p": float(p_ex_hl),
        },
    }


def run_robustness_and_sensitivity(df: pd.DataFrame) -> dict:
    """Robustness: exclude 2020 COVID shock; Sensitivity: alternative realized-vol regime."""
    post_2020 = df[df["date"] >= "2021-01-01"].dropna(subset=["vol_regime"]).copy()
    hi = post_2020[post_2020["vol_regime"] == "High"]["hl_range_pct"].dropna().values
    lo = post_2020[post_2020["vol_regime"] == "Low"]["hl_range_pct"].dropna().values
    u_post, p_post = stats.mannwhitneyu(hi, lo, alternative="two-sided")

    # Sensitivity: define High/Low vol regime using rv_20d > rolling 60d median instead of VIX
    rv_med = df["rv_20d"].rolling(60, min_periods=20).median()
    df_sens = df.dropna(subset=["rv_20d"]).copy()
    df_sens["rv_regime"] = np.where(df_sens["rv_20d"] > rv_med.loc[df_sens.index], "High", "Low")
    hi_rv = df_sens[df_sens["rv_regime"] == "High"]["hl_range_pct"].dropna().values
    lo_rv = df_sens[df_sens["rv_regime"] == "Low"]["hl_range_pct"].dropna().values
    u_rv, p_rv = stats.mannwhitneyu(hi_rv, lo_rv, alternative="two-sided")

    return {
        "post_2020_vol_regime_hl": {
            "n_high": len(hi),
            "n_low": len(lo),
            "high_median": round(float(np.median(hi)), 6),
            "low_median": round(float(np.median(lo)), 6),
            "mw_p": float(p_post),
            "cohens_d": round(cohens_d(hi, lo), 4),
        },
        "rv_regime_sensitivity_hl": {
            "n_high": len(hi_rv),
            "n_low": len(lo_rv),
            "high_median": round(float(np.median(hi_rv)), 6),
            "low_median": round(float(np.median(lo_rv)), 6),
            "mw_p": float(p_rv),
            "cohens_d": round(cohens_d(hi_rv, lo_rv), 4),
        },
    }


def main():
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    summary = {
        "exp1": run_exp1(df),
        "exp2": run_exp2(df),
        "exp3": run_exp3(df),
        "exp4": run_exp4(df),
        "exp5": run_exp5(df),
        "robustness": run_robustness_and_sensitivity(df),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
