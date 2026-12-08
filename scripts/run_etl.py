
import logging
from time import perf_counter

from src.config import ASSETS, DEFAULT_PERIOD, DEFAULT_INTERVAL
from src.data.extract import fetch_multiple_assets
from src.data.transform import transform_market_data
from src.data.validate import validate_market_data
from src.data.load import load_market_data
from src.database.init_db import initialize_database


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def main():

    start_time = perf_counter()

    logger.info("Starting MarketLens ETL pipeline")

    # Initialize database
    initialize_database()

    # Extract
    logger.info("Step 1: Extract")

    raw_df = fetch_multiple_assets(
        symbols=list(ASSETS.keys()),
        period=DEFAULT_PERIOD,
        interval=DEFAULT_INTERVAL
    )

    # Transform
    logger.info("Step 2: Transform")

    clean_df = transform_market_data(raw_df)

    # Validate
    logger.info("Step 3: Validate")

    validate_market_data(clean_df)

    missing_symbols = (
        set(ASSETS) - set(clean_df["symbol"].unique())
    )

    if missing_symbols:
        raise RuntimeError(
            f"Incomplete extraction: {missing_symbols}"
        )

    # Load
    logger.info("Step 4: Load")

    load_market_data(clean_df)

    duration = perf_counter() - start_time

    logger.info(
        "ETL completed successfully in %.2f seconds",
        duration
    )

    logger.info(
        "Processed %d records across %d instruments",
        len(clean_df),
        clean_df["symbol"].nunique()
    )


if __name__ == "__main__":
    main()
