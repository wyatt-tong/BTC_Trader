# Crypto Quant Research Project

A cleaned BTC trend-following research project with data pulling, feature engineering, strategy generation, backtesting, and Sharpe-based parameter optimization.

## Project Structure

- `crypto_quant/`: core package modules
- `data/raw/`: pulled market data (e.g. Coinbase candles)
- `data/processed/`: feature-engineered datasets
- `results/`: optimization and backtest output files
- `Backtest.py`: default best-config backtest entrypoint
- `OptimizeStrategy.py`: grid-search optimizer entrypoint
- `DataPulling.py`: fetch raw datasets
- `DataStandardization.py`: build standardized features

## Quick Start

Use the project venv:

```bash
.venv/bin/python DataPulling.py
.venv/bin/python DataStandardization.py
.venv/bin/python Backtest.py
.venv/bin/python OptimizeStrategy.py
```

## Default Backtest Config

`Backtest.py` runs the current best in-sample Sharpe config:

- `lookback_h=240`
- `enter_score=1.0`
- `er_enter=0.3`
- `vol_th=0.8`
- `dist_max=2.0`
- `atr_mult=5.0`

