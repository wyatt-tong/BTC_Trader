import numpy as np
import pandas as pd


def prepare_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["ts"] = pd.to_datetime(out["ts"], utc=True)
    out = out.sort_values("ts").drop_duplicates("ts")

    full_range = pd.date_range(out["ts"].iloc[0], out["ts"].iloc[-1], freq="1h", tz="UTC")
    out = out.set_index("ts").reindex(full_range)

    out["close"] = out["close"].ffill()
    out["open"] = out["open"].fillna(out["close"])
    out["high"] = out["high"].fillna(out["close"])
    out["low"] = out["low"].fillna(out["close"])
    out["volume"] = out["volume"].fillna(0)

    return out.reset_index().rename(columns={"index": "ts"})


def build_market_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["log_close"] = np.log(out["close"])

    out["ret_1h"] = out["log_close"].diff(1)
    out["ret_24h"] = out["log_close"].diff(24)

    out["vol_24h"] = out["ret_1h"].rolling(24).std()
    out["vol_48h"] = out["ret_1h"].rolling(48).std()

    tr = np.maximum(
        out["high"] - out["low"],
        np.maximum(
            (out["high"] - out["close"].shift()).abs(),
            (out["low"] - out["close"].shift()).abs(),
        ),
    )
    out["atr_24h"] = tr.rolling(24).mean()
    out["atr_trend"] = out["atr_24h"].ewm(span=24).mean()

    out["vol_ma_48h"] = out["volume"].rolling(48).mean()
    out["vol_ratio"] = out["volume"] / out["vol_ma_48h"]
    out["realized_vol"] = out["ret_1h"].rolling(48).std() * np.sqrt(24 * 365)

    return out


def add_efficiency_ratio(df: pd.DataFrame, window: int = 24) -> pd.DataFrame:
    out = df.copy()
    direction = (out["close"] - out["close"].shift(window)).abs()
    volatility = out["close"].diff().abs().rolling(window).sum()
    out["eff_ratio"] = direction / volatility
    return out


def add_trend_quality_features(df: pd.DataFrame, ema_span: int = 72) -> pd.DataFrame:
    out = df.copy()
    out["ema_72"] = out["close"].ewm(span=ema_span, adjust=False).mean()
    atr = out["atr_24h"].replace(0, np.nan)
    out["dist_atr"] = (out["close"] - out["ema_72"]) / atr
    return out


def add_vol_regime_filter(df: pd.DataFrame, lookback: int = 168) -> pd.DataFrame:
    out = df.copy()

    def last_pct_rank(values: np.ndarray) -> float:
        series = pd.Series(values)
        return float(series.rank(pct=True).iloc[-1])

    out["vol_rank"] = out["realized_vol"].rolling(lookback).apply(last_pct_rank, raw=True)
    return out
