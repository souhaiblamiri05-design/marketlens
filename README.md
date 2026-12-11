
# MarketLens

MarketLens is a financial market analytics dashboard designed
to collect, process, analyze, and visualize historical
financial market data.

## Project Overview

The project covers 12 financial instruments across four
asset classes:

- Equities
- Market indices
- Cryptocurrencies
- Commodity futures

## Features

### Implemented

- Historical financial data extraction using Yahoo Finance
- Configurable multi-asset extraction pipeline
- Data transformation and schema standardization
- Financial data quality validation
- Structured logging and error handling
- CSV data export
- PostgreSQL relational database integration
- Docker Compose infrastructure
- SQLAlchemy and Psycopg database connectivity
- Transactional batch upserts
- Composite primary keys and database constraints
- End-to-end ETL pipeline
- Environment-based database configuration
### Planned


- Financial performance and risk analytics
- Interactive financial dashboard
- Portfolio analysis
- Automated testing
- Docker deployment

## Technology Stack

- Python
- Pandas
- NumPy
- yfinance
- PostgreSQL (planned)
- SQLAlchemy (planned)
- Streamlit (planned)
- Plotly (planned)
- Docker (planned)

## Getting Started

Create a virtual environment and install dependencies:

    uv venv --python 3.12
    source .venv/bin/activate
    uv pip install -r requirements.txt

Run the data pipeline:

    python -m scripts.fetch_data

The processed dataset is exported to:

    data/processed/market_data.csv

## Data Source

Historical market data is retrieved through yfinance.

## Disclaimer

This project is intended for educational and analytical
purposes only and does not provide financial advice.

## Project Status

Under active development.


## Database Setup

Start the PostgreSQL database:

    cp .env.example .env
    docker compose up -d

Configure the database credentials in `.env`
before starting the container for the first time.

Initialize the database schema:

    python -m src.database.init_db

Run the complete ETL pipeline:

    python -m scripts.run_etl

The pipeline extracts, transforms, validates,
and loads financial market data into PostgreSQL.

Existing observations are updated using upsert
operations, preventing duplicate records.

## Database Architecture

- assets: Financial instrument metadata
- market_prices: Historical daily OHLCV data

The tables are connected through the instrument symbol.
Historical observations are uniquely identified by
the composite primary key (symbol, date).
