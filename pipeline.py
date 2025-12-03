#!/usr/bin/env python3
"""
Market Data Pipeline
--------------------

A minimal market data pipeline for daily OHLCV prices:

- Fetches daily price data for a set of tickers using `yfinance`.
- Normalises the data into a clean pandas DataFrame.
- Saves:
    - One CSV per ticker (raw)
    - A combined "close prices" panel (processed)

This is meant to demonstrate data engineering basics for quant workflows.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List

import pandas as pd
import yfinance as yf


DATA_DIR_RAW = "data/raw"
DATA_DIR_PROCESSED = "data/processed"


@dataclass
class PipelineConfig:
    tickers: List[str]
    start_date: str  # e.g. "2018-01-01"
    end_date: str    # e.g. "2024-12-31"


def ensure_directories() -> None:
    os.makedirs(DATA_DIR_RAW, exist_ok=True)
    os.makedirs(DATA_DIR_PROCESSED, exist_ok=True)


def fetch_ticker_data(ticker: str, start: str, end: str) -> pd.DataFrame:
    """
    Fetch daily historical OHLCV data for a single ticker using yfinance.
    """
    print(f"Fetching data for {ticker} from {start} to {end}...")
    df = yf.download(ticker, start=start, end=end, progress=False)
    if df.empty:
        raise ValueError(f"No data returned for {ticker}")
    df.index.name = "date"
    df.reset_index(inplace=True)
    df["ticker"] = ticker
    return df


def save_raw_data(df: pd.DataFrame, ticker: str) -> str:
    """
    Save raw OHLCV data for one ticker to CSV.
    """
    path = os.path.join(DATA_DIR_RAW, f"{ticker}.csv")
    df.to_csv(path, index=False)
    print(f"Saved raw data for {ticker} -> {path}")
    return path


def build_close_price_panel(dfs: List[pd.DataFrame]) -> pd.DataFrame:
    """
    Take a list of OHLCV DataFrames and build a wide-panel of close prices.
    Columns: date, TICKER1, TICKER2, ...
    """
    close_frames = []
    for df in dfs:
        ticker = df["ticker"].iloc[0]
        tmp = df[["date", "Close"]].copy()
        tmp.rename(columns={"Close": ticker}, inplace=True)
        close_frames.append(tmp)

    panel = close_frames[0]
    for tmp in close_frames[1:]:
        panel = panel.merge(tmp, on="date", how="outer")

    panel.sort_values("date", inplace=True)
    return panel


def run_pipeline(config: PipelineConfig) -> None:
    ensure_directories()

    all_dfs: List[pd.DataFrame] = []

    for ticker in config.tickers:
        df = fetch_ticker_data(ticker, config.start_date, config.end_date)
        save_raw_data(df, ticker)
        all_dfs.append(df)

    # Build processed close price panel
    panel = build_close_price_panel(all_dfs)
    processed_path = os.path.join(DATA_DIR_PROCESSED, "close_prices_panel.csv")
    panel.to_csv(processed_path, index=False)
    print(f"Saved processed close price panel -> {processed_path}")


def main() -> None:
    # Default configuration (can be edited or driven from env/CLI later)
    config = PipelineConfig(
        tickers=["AAPL", "MSFT", "GOOG", "AMZN"],
        start_date="2018-01-01",
        end_date="2024-12-31",
    )
    run_pipeline(config)


if __name__ == "__main__":
    main()
