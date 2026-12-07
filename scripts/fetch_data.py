
import logging
from pathlib import Path

from src.config import ASSETS, DEFAULT_PERIOD, DEFAULT_INTERVAL
from src.data.extract import fetch_multiple_assets
from src.data.transform import transform_market_data
from src.data.validate import validate_market_data


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def main():

    symbols = list(ASSETS.keys())

    # Extract
    raw_df = fetch_multiple_assets(
        symbols=symbols,
        period=DEFAULT_PERIOD,
        interval=DEFAULT_INTERVAL
    )

    # Transform
    clean_df = transform_market_data(raw_df)

    # Validate
    validate_market_data(clean_df)

    # Check extraction completeness
    missing_symbols = (
        set(symbols) - set(clean_df["symbol"].unique())
    )

    if missing_symbols:
        logging.warning(
            "Missing instruments: %s", missing_symbols
        )

    # Display dataset summary
    print("\nDataset dimensions:")
    print(clean_df.shape)

    print("\nObservations per instrument:")
    print(clean_df.groupby("symbol").size())

    print("\nMissing values:")
    print(clean_df.isna().sum())

    print("\nData types:")
    print(clean_df.dtypes)

    print("\nFirst five observations:")
    print(clean_df.head().to_string(index=False))

    # Export locally
    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "market_data.csv"

    clean_df.to_csv(output_file, index=False)

    logging.info("Dataset exported to %s", output_file)


if __name__ == "__main__":
    main()
