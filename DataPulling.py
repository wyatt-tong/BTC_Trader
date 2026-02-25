from datetime import datetime, timezone

from crypto_quant.data_pulling import fetch_coinbase_candles, fetch_fred_basis
from crypto_quant.paths import DATA_RAW_DIR, ensure_dirs

__all__ = ["fetch_coinbase_candles", "fetch_fred_basis", "pull_default_data"]


def pull_default_data() -> None:
    ensure_dirs()
    end_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    candles = fetch_coinbase_candles(
        product_id="BTC-USD",
        granularity_sec=3600,
        start_iso="2022-01-01T00:00:00Z",
        end_iso=end_iso,
    )
    candles_path = DATA_RAW_DIR / "btc_1h_coinbase.csv"
    candles.to_csv(candles_path, index=False, float_format="%.10f")

    basis = fetch_fred_basis()
    basis_path = DATA_RAW_DIR / "btc_basis_fred.csv"
    basis.to_csv(basis_path, index=False, float_format="%.10f")

    print(f"saved {candles_path} ({len(candles)} rows)")
    print(f"saved {basis_path} ({len(basis)} rows)")


if __name__ == "__main__":
    pull_default_data()
