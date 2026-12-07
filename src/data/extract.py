
import logging

import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)


def fetch_market_data(
    symbol: str,
    period: str = "5y",
    interval: str = "1d"
) -> pd.DataFrame:

    """Retrieve historical financial data for a single instrument."""

    logger.info("Fetching data for %s", symbol)

    ticker = yf.Ticker(symbol)

    df = ticker.history(
        period=period,
        interval=interval,
        auto_adjust=False,
        raise_errors=True
    )

    if df.empty:
        raise ValueError(f"No data returned for {symbol}")

    df["Symbol"] = symbol

    logger.info("Retrieved %d observations for %s", len(df), symbol)

    return df


def fetch_multiple_assets(
    symbols: list[str],
    period: str = "5y",
    interval: str = "1d"
) -> pd.DataFrame:

    """Retrieve and combine historical data for multiple instruments."""

    datasets = []

    for symbol in symbols:
        try:
            df = fetch_market_data(symbol, period, interval)
            datasets.append(df)

        except Exception as error:
            logger.error("Extraction failed for %s: %s", symbol, error)

    if not datasets:
        raise RuntimeError("No financial data could be retrieved")

    return pd.concat(datasets)
