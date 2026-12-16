"""
Reproducible Research Entry Point
Project: Market Microstructure & Liquidity Research

Runs feature engineering on cleaned datasets and executes Experiments 1-5,
saving the master dataset to data/master_daily_research.csv and figures to plots/.
"""

import json
from src.feature_engineering import build_master_dataset
from src.run_experiments import (
    run_exp1,
    run_exp2,
    run_exp3,
    run_exp4,
    run_exp5,
    run_robustness_and_sensitivity,
)


def main():
    master_df, val_info = build_master_dataset()
    print("Master dataset built:", json.dumps(val_info, indent=2))

    summary = {
        "exp1": run_exp1(master_df),
        "exp2": run_exp2(master_df),
        "exp3": run_exp3(master_df),
        "exp4": run_exp4(master_df),
        "exp5": run_exp5(master_df),
        "robustness": run_robustness_and_sensitivity(master_df),
    }
    print("Experiments completed. Summary:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
