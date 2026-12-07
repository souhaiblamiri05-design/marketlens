
import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def validate_market_data(df: pd.DataFrame) -> None:
    """Validate the structure and consistency of market data."""

    if df.empty:
        raise ValueError("Dataset is empty")

    required_columns = [
        "date", "symbol", "open", "high", "low",
        "close", "adj_close", "volume",
        "dividends", "stock_splits"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Check missing essential values
    essential_columns = [
        "date", "symbol", "open",
        "high", "low", "close", "adj_close"
    ]

    if df[essential_columns].isna().any().any():
        raise ValueError("Missing essential financial values")

    # Check duplicate observations
    duplicates = df.duplicated(
        subset=["symbol", "date"]
    ).sum()

    if duplicates > 0:
        raise ValueError(
            f"Found {duplicates} duplicate observations"
        )

    # Check non-finite prices
    price_columns = [
        "open", "high", "low", "close", "adj_close"
    ]

    if not np.isfinite(df[price_columns]).all().all():
        raise ValueError("Non-finite prices detected")

    # Check OHLC consistency
    invalid_prices = (
        (df["high"] < df["low"]) |
        (df["high"] < df["open"]) |
        (df["high"] < df["close"]) |
        (df["low"] > df["open"]) |
        (df["low"] > df["close"])
    )

    if invalid_prices.any():
        invalid_records = df.loc[
            invalid_prices,
            ["date", "symbol", "open", "high", "low", "close"]
        ]

        logger.error(
            "Invalid OHLC records:\n%s",
            invalid_records.to_string(index=False)
        )

        raise ValueError(
            f"Found {invalid_prices.sum()} invalid OHLC records"
        )
    # Check negative volume
    if (df["volume"] < 0).any():
        raise ValueError("Negative trading volume detected")

    logger.info(
        "Validation successful: %d records checked",
        len(df)
    )
