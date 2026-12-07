
import logging

import pandas as pd

logger = logging.getLogger(__name__)


def transform_market_data(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize historical financial market data."""

    df = df.copy()

    initial_rows = len(df)

    # Convert the date index into a column
    df = df.reset_index()

    # Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Preserve the local trading date
    df["date"] = pd.to_datetime(
        df["date"].map(lambda timestamp: timestamp.date())
    )

    # Remove identical duplicate records
    df = df.drop_duplicates()

    # Convert volume to a nullable integer
    df["volume"] = df["volume"].astype("Int64")

    # Define the final column order
    columns = [
        "date",
        "symbol",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "dividends",
        "stock_splits"
    ]

    df = df[columns]

    # Sort observations
    df = df.sort_values(
        by=["symbol", "date"]
    ).reset_index(drop=True)

    logger.info(
        "Transformation completed: %d -> %d rows",
        initial_rows,
        len(df)
    )

    return df
