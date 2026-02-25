import time
from datetime import datetime, timedelta, timezone
from io import StringIO

import pandas as pd
import requests

COINBASE_BASE_URL = "https://api.exchange.coinbase.com"
FRED_BASIS_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=BTCFNG"


def _iso_to_dt(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _dt_to_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def fetch_coinbase_candles(
    product_id: str = "BTC-USD",
    granularity_sec: int = 3600,
    start_iso: str | None = None,
    end_iso: str | None = None,
    sleep_sec: float = 0.25,
) -> pd.DataFrame:
    """Fetch Coinbase candles between start and end timestamps (inclusive window paging)."""
    if not start_iso or not end_iso:
        raise ValueError("Both start_iso and end_iso are required.")

    url = f"{COINBASE_BASE_URL}/products/{product_id}/candles"
    start_dt = _iso_to_dt(start_iso)
    end_dt = _iso_to_dt(end_iso)
    step = granularity_sec * 300  # Coinbase limit is 300 candles per request.

    rows = []
    current = start_dt

    while current < end_dt:
        page_end = min(end_dt, current + timedelta(seconds=step))
        response = requests.get(
            url,
            params={
                "granularity": granularity_sec,
                "start": _dt_to_iso(current),
                "end": _dt_to_iso(page_end),
            },
            timeout=30,
        )
        response.raise_for_status()
        rows.extend(response.json() or [])
        current = page_end
        time.sleep(sleep_sec)

    df = pd.DataFrame(rows, columns=["time", "low", "high", "open", "close", "volume"])
    if df.empty:
        return pd.DataFrame(columns=["ts", "open", "high", "low", "close", "volume"])

    df["ts"] = pd.to_datetime(df["time"], unit="s", utc=True)
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return (
        df[["ts", "open", "high", "low", "close", "volume"]]
        .dropna()
        .sort_values("ts")
        .drop_duplicates("ts")
        .reset_index(drop=True)
    )


def fetch_fred_basis(url: str = FRED_BASIS_URL) -> pd.DataFrame:
    """Fetch BTC basis-like series from FRED and convert percentage to decimal."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    basis = pd.read_csv(StringIO(response.text))
    basis["ts"] = pd.to_datetime(basis["DATE"], utc=True)
    basis["basis"] = pd.to_numeric(basis["BTCFNG"], errors="coerce") / 100.0
    return basis[["ts", "basis"]].dropna().sort_values("ts").reset_index(drop=True)
