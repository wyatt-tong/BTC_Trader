import pandas as pd

from crypto_quant.features import (
    add_efficiency_ratio,
    add_trend_quality_features,
    add_vol_regime_filter,
    build_market_features,
    prepare_ohlcv,
)
from crypto_quant.paths import PROCESSED_FEATURES_PATH, RAW_OHLCV_PATH, ensure_dirs

# Backward-compatible re-exports.
__all__ = [
    "prepare_ohlcv",
    "build_market_features",
    "add_trend_quality_features",
    "add_efficiency_ratio",
    "add_vol_regime_filter",
    "build_standardized_dataset",
]


def build_standardized_dataset(
    input_path: str = str(RAW_OHLCV_PATH),
    output_path: str = str(PROCESSED_FEATURES_PATH),
) -> pd.DataFrame:
    data = pd.read_csv(input_path)
    data = prepare_ohlcv(data)
    data = build_market_features(data)
    data = add_trend_quality_features(data)
    data = add_efficiency_ratio(data)
    data = add_vol_regime_filter(data)
    data.to_csv(output_path, index=False, float_format="%.10f")
    return data


if __name__ == "__main__":
    ensure_dirs()
    df = build_standardized_dataset()
    print(f"saved {PROCESSED_FEATURES_PATH} ({len(df)} rows)")
