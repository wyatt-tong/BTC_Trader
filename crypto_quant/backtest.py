import numpy as np
import pandas as pd


def backtest_long_flat(
    df: pd.DataFrame,
    fee_bps: float = 5.0,
    slippage_bps: float = 2.0,
) -> pd.DataFrame:
    out = df.copy()
    out["pos_exec"] = out["position"].shift(1).fillna(0.0)
    out["gross_ret"] = out["pos_exec"] * out["ret_1h"].fillna(0.0)
    out["trade"] = out["position"].diff().fillna(0.0).abs()

    cost_per_trade = (fee_bps + slippage_bps) / 10_000.0
    out["cost"] = out["trade"] * cost_per_trade
    out["net_ret"] = out["gross_ret"] - out["cost"]
    out["equity"] = np.exp(out["net_ret"].cumsum())
    return out


def performance_summary(bt: pd.DataFrame, periods_per_year: int = 24 * 365) -> dict:
    ret = bt["net_ret"].dropna()
    if len(ret) < 10:
        return {"warning": "not enough data"}

    ann_return = np.exp(ret.mean() * periods_per_year) - 1
    ann_vol = ret.std() * np.sqrt(periods_per_year)
    sharpe = (ret.mean() / ret.std()) * np.sqrt(periods_per_year) if ret.std() > 0 else np.nan

    equity = bt["equity"].ffill()
    drawdown = equity / equity.cummax() - 1

    trades = int(bt["trade"].sum())
    trades_per_day = trades / (len(bt) / 24)

    return {
        "annual_return": float(ann_return),
        "annual_vol": float(ann_vol),
        "sharpe": float(sharpe),
        "max_drawdown": float(drawdown.min()),
        "num_trades": trades,
        "trades_per_day": float(trades_per_day),
        "start": str(bt["ts"].iloc[0]),
        "end": str(bt["ts"].iloc[-1]),
    }
