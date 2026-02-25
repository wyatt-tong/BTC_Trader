import numpy as np
import pandas as pd


def compute_trend_score(df: pd.DataFrame, lookback_h: int = 24) -> pd.DataFrame:
    out = df.copy()

    if "log_close" not in out.columns:
        out["log_close"] = np.log(out["close"])

    out[f"ret_{lookback_h}h"] = out["log_close"].diff(lookback_h)
    out["trend_score"] = out[f"ret_{lookback_h}h"] / (out["vol_48h"] * np.sqrt(lookback_h))
    return out


def generate_position_continuous(
    df: pd.DataFrame,
    scale: float = 0.6,
    max_pos: float = 1.0,
    smoothing_span: int = 12,
) -> pd.DataFrame:
    out = df.copy()
    pos = (scale * out["trend_score"]).clip(lower=0, upper=max_pos)
    out["position"] = pos.ewm(span=smoothing_span).mean()
    return out


def generate_position_vol_target(
    df: pd.DataFrame,
    scale: float = 0.6,
    target_vol: float = 0.20,
    max_pos: float = 1.5,
    vol_rank_cutoff: float = 0.8,
    smoothing_span: int = 12,
) -> pd.DataFrame:
    out = df.copy()

    raw_signal = out["trend_score"].clip(lower=0)
    vol_adj = (target_vol / out["realized_vol"]).clip(0, 3)
    vol_filter = out["vol_rank"] < vol_rank_cutoff

    pos = scale * raw_signal * vol_adj
    pos = pos.where(vol_filter, 0).clip(0, max_pos)
    out["position"] = pos.ewm(span=smoothing_span).mean()
    return out


def generate_position_binary(
    df: pd.DataFrame,
    enter_score: float = 1.0,
    er_enter: float = 0.35,
    vol_th: float = 1.0,
    dist_max: float = 3.0,
    atr_mult: float = 100.0,
) -> pd.DataFrame:
    out = df.copy()

    pos = 0
    highest = 0.0
    positions = []

    for _, row in out.iterrows():
        score = row["trend_score"]
        er = row["eff_ratio"]
        vr = row["vol_ratio"]
        dist = row["dist_atr"]
        atr = row["atr_24h"]
        price = row["close"]

        if pos == 0:
            if score > enter_score and er > er_enter and vr > vol_th and dist < dist_max:
                pos = 1
                highest = price
        else:
            highest = max(highest, price)
            stop = highest - atr_mult * atr
            if price < stop:
                pos = 0

        positions.append(pos)

    out["position"] = positions
    return out
