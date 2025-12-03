# Market Data Pipeline (Daily OHLCV to CSV)
A minimal market data pipeline that downloads daily OHLCV data for selected tickers.

## What It Does
1. Fetches data using yfinance
2. Saves raw CSV per ticker
3. Builds a processed panel of closing prices

## Requirements
- Python 3.9+
- pandas
- yfinance

## Usage
python pipeline.py

## Output
data/raw/*.csv  
data/processed/close_prices_panel.csv
