import pandas as pd

from crypto_quant.backtest import backtest_long_flat, performance_summary
from crypto_quant.paths import BEST_TAIL_PATH, PROCESSED_FEATURES_PATH, ensure_dirs
from crypto_quant.strategy import compute_trend_score, generate_position_binary

# Backward-compatible alias used by older notebooks/scripts.
generate_position = generate_position_binary


def run_default_backtest(data_path: str = str(PROCESSED_FEATURES_PATH)) -> tuple[dict, pd.DataFrame]:
    df = pd.read_csv(data_path)
    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed:")], errors="ignore")
    df["ts"] = pd.to_datetime(df["ts"], utc=True)

    df = compute_trend_score(df, lookback_h=240)
    df = generate_position_binary(
        df,
        enter_score=1.0,
        er_enter=0.3,
        vol_th=0.8,
        dist_max=2.0,
        atr_mult=5.0,
    )

    bt = backtest_long_flat(df, fee_bps=5.0, slippage_bps=2.0)
    return performance_summary(bt), bt


if __name__ == "__main__":
    ensure_dirs()
    summary, bt = run_default_backtest()
    print(summary)

    tail = bt[["ts", "close", "trend_score", "eff_ratio", "vol_ratio", "position", "equity"]].tail(10)
    tail.to_csv(BEST_TAIL_PATH, index=False)
    print(f"saved {BEST_TAIL_PATH}")
