"""Core package for BTC trend-following research and backtesting."""

from .backtest import backtest_long_flat, performance_summary
from .features import (
    add_efficiency_ratio,
    add_trend_quality_features,
    add_vol_regime_filter,
    build_market_features,
    prepare_ohlcv,
)
from .strategy import (
    compute_trend_score,
    generate_position_binary,
    generate_position_continuous,
    generate_position_vol_target,
)

__all__ = [
    "prepare_ohlcv",
    "build_market_features",
    "add_trend_quality_features",
    "add_efficiency_ratio",
    "add_vol_regime_filter",
    "compute_trend_score",
    "generate_position_binary",
    "generate_position_continuous",
    "generate_position_vol_target",
    "backtest_long_flat",
    "performance_summary",
]
