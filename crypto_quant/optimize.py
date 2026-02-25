import itertools
import math
import time
from pathlib import Path

import pandas as pd

from .backtest import backtest_long_flat, performance_summary
from .strategy import (
    compute_trend_score,
    generate_position_binary,
    generate_position_continuous,
    generate_position_vol_target,
)


def load_data(path: Path | str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed:")], errors="ignore")
    df["ts"] = pd.to_datetime(df["ts"], utc=True)
    return df.sort_values("ts").reset_index(drop=True)


def _evaluate(df_with_position: pd.DataFrame, fee_bps: float, slippage_bps: float) -> dict | None:
    bt = backtest_long_flat(df_with_position, fee_bps=fee_bps, slippage_bps=slippage_bps)
    summary = performance_summary(bt)
    sharpe = summary.get("sharpe")
    if sharpe is None or not math.isfinite(sharpe):
        return None
    return summary


def optimize(data_path: Path | str, fee_bps: float = 5.0, slippage_bps: float = 2.0) -> pd.DataFrame:
    base = load_data(data_path)
    results = []
    checked = 0

    lookbacks = [24, 48, 72, 96, 168, 240]
    vol_target_grid = list(itertools.product([0.2, 0.4, 0.6], [0.15, 0.20, 0.25], [1.0, 1.5, 2.0], [0.75, 0.85], [6, 12]))
    continuous_grid = list(itertools.product([0.2, 0.4, 0.6, 0.8], [0.8, 1.2, 1.6], [6, 12, 24]))
    binary_grid = list(itertools.product([0.8, 1.0], [0.3, 0.4], [0.8, 1.0], [2.0, 3.0], [3.0, 5.0]))

    total = len(lookbacks) * (len(vol_target_grid) + len(continuous_grid) + len(binary_grid))
    start_time = time.time()

    for lookback in lookbacks:
        feature_df = compute_trend_score(base, lookback_h=lookback)

        for scale, target_vol, max_pos, vol_rank_cutoff, smoothing_span in vol_target_grid:
            df_sig = generate_position_vol_target(
                feature_df,
                scale=scale,
                target_vol=target_vol,
                max_pos=max_pos,
                vol_rank_cutoff=vol_rank_cutoff,
                smoothing_span=smoothing_span,
            )
            summary = _evaluate(df_sig, fee_bps, slippage_bps)
            if summary:
                results.append(
                    {
                        "strategy": "vol_target",
                        "lookback_h": lookback,
                        "scale": scale,
                        "target_vol": target_vol,
                        "max_pos": max_pos,
                        "vol_rank_cutoff": vol_rank_cutoff,
                        "smoothing_span": smoothing_span,
                        **summary,
                    }
                )
            checked += 1

        for scale, max_pos, smoothing_span in continuous_grid:
            df_sig = generate_position_continuous(feature_df, scale=scale, max_pos=max_pos, smoothing_span=smoothing_span)
            summary = _evaluate(df_sig, fee_bps, slippage_bps)
            if summary:
                results.append(
                    {
                        "strategy": "continuous",
                        "lookback_h": lookback,
                        "scale": scale,
                        "target_vol": None,
                        "max_pos": max_pos,
                        "vol_rank_cutoff": None,
                        "smoothing_span": smoothing_span,
                        **summary,
                    }
                )
            checked += 1

        for enter_score, er_enter, vol_th, dist_max, atr_mult in binary_grid:
            df_sig = generate_position_binary(
                feature_df,
                enter_score=enter_score,
                er_enter=er_enter,
                vol_th=vol_th,
                dist_max=dist_max,
                atr_mult=atr_mult,
            )
            summary = _evaluate(df_sig, fee_bps, slippage_bps)
            if summary:
                results.append(
                    {
                        "strategy": "binary_filter",
                        "lookback_h": lookback,
                        "scale": None,
                        "target_vol": None,
                        "max_pos": None,
                        "vol_rank_cutoff": None,
                        "smoothing_span": None,
                        "enter_score": enter_score,
                        "er_enter": er_enter,
                        "vol_th": vol_th,
                        "dist_max": dist_max,
                        "atr_mult": atr_mult,
                        **summary,
                    }
                )
            checked += 1

        elapsed = time.time() - start_time
        print(f"[lookback={lookback}] progress: {checked}/{total}, elapsed={elapsed:.1f}s")

    return pd.DataFrame(results).sort_values("sharpe", ascending=False).reset_index(drop=True)
