from crypto_quant.strategy import (
    compute_trend_score,
    generate_position_binary,
    generate_position_continuous,
    generate_position_vol_target,
)

# Backward-compatible alias used by older notebooks/scripts.
generate_position = generate_position_binary

__all__ = [
    "compute_trend_score",
    "generate_position_binary",
    "generate_position_continuous",
    "generate_position_vol_target",
    "generate_position",
]
