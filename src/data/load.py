
import logging

import pandas as pd
from sqlalchemy import text

from src.config import ASSET_METADATA
from src.database.connection import get_engine


logger = logging.getLogger(__name__)


ASSET_UPSERT = text("""
    INSERT INTO assets (
        symbol, name, asset_class, currency
    )
    VALUES (
        :symbol, :name, :asset_class, :currency
    )
    ON CONFLICT (symbol)
    DO UPDATE SET
        name = EXCLUDED.name,
        asset_class = EXCLUDED.asset_class,
        currency = EXCLUDED.currency
""")


PRICE_UPSERT = text("""
    INSERT INTO market_prices (
        symbol, date, open, high, low,
        close, adj_close, volume,
        dividends, stock_splits
    )
    VALUES (
        :symbol, :date, :open, :high, :low,
        :close, :adj_close, :volume,
        :dividends, :stock_splits
    )
    ON CONFLICT (symbol, date)
    DO UPDATE SET
        open = EXCLUDED.open,
        high = EXCLUDED.high,
        low = EXCLUDED.low,
        close = EXCLUDED.close,
        adj_close = EXCLUDED.adj_close,
        volume = EXCLUDED.volume,
        dividends = EXCLUDED.dividends,
        stock_splits = EXCLUDED.stock_splits
""")


def load_market_data(
    df: pd.DataFrame,
    batch_size: int = 1000
) -> None:
    """Load financial data into PostgreSQL using upserts."""

    if df.empty:
        raise ValueError("Cannot load an empty dataset")

    if batch_size <= 0:
        raise ValueError("Batch size must be positive")

    asset_records = [
        {
            "symbol": symbol,
            "name": metadata[0],
            "asset_class": metadata[1],
            "currency": metadata[2]
        }
        for symbol, metadata in ASSET_METADATA.items()
    ]

    prices = df.copy()

    prices["date"] = prices["date"].dt.date

    prices = prices.astype(object).where(
        pd.notna(prices), None
    )

    price_records = prices.to_dict(orient="records")

    engine = get_engine()

    try:
        with engine.begin() as connection:

            connection.execute(
                ASSET_UPSERT,
                asset_records
            )

            logger.info(
                "Upserted %d asset records",
                len(asset_records)
            )

            for start in range(
                0, len(price_records), batch_size
            ):

                batch = price_records[
                    start:start + batch_size
                ]

                connection.execute(
                    PRICE_UPSERT,
                    batch
                )

                logger.info(
                    "Processed %d/%d price records",
                    start + len(batch),
                    len(price_records)
                )

        logger.info(
            "Database transaction committed: "
            "%d price records processed",
            len(price_records)
        )

    finally:
        engine.dispose()
