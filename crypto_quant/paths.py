from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
RESULTS_DIR = PROJECT_ROOT / "results"

RAW_OHLCV_PATH = DATA_RAW_DIR / "btc_1h_coinbase.csv"
PROCESSED_FEATURES_PATH = DATA_PROCESSED_DIR / "standardized_data.csv"
OPTIMIZATION_RESULTS_PATH = RESULTS_DIR / "optimization_results.csv"
BEST_TAIL_PATH = RESULTS_DIR / "best_strategy_tail.csv"


def ensure_dirs() -> None:
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
