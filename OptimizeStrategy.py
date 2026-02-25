import pandas as pd

from crypto_quant.optimize import optimize
from crypto_quant.paths import OPTIMIZATION_RESULTS_PATH, PROCESSED_FEATURES_PATH, ensure_dirs


def run_optimization() -> pd.DataFrame:
    ensure_dirs()
    results = optimize(PROCESSED_FEATURES_PATH, fee_bps=5.0, slippage_bps=2.0)
    results.to_csv(OPTIMIZATION_RESULTS_PATH, index=False)
    return results


if __name__ == "__main__":
    pd.set_option("display.max_columns", None)
    res = run_optimization()

    if res.empty:
        print("No valid results produced.")
    else:
        print("\nTop 10 by Sharpe:")
        cols = [
            "strategy",
            "lookback_h",
            "scale",
            "target_vol",
            "max_pos",
            "vol_rank_cutoff",
            "smoothing_span",
            "enter_score",
            "er_enter",
            "vol_th",
            "dist_max",
            "atr_mult",
            "sharpe",
            "annual_return",
            "annual_vol",
            "max_drawdown",
            "num_trades",
        ]
        print(res[[c for c in cols if c in res.columns]].head(10).to_string(index=False))
        print("\nBest config:")
        print(res.iloc[0].to_dict())
        print(f"\nsaved {OPTIMIZATION_RESULTS_PATH}")
