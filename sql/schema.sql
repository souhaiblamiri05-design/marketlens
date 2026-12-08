
CREATE TABLE IF NOT EXISTS assets (
    symbol VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    asset_class VARCHAR(30) NOT NULL,
    currency VARCHAR(10) NOT NULL,

    CONSTRAINT valid_asset_class CHECK (
        asset_class IN (
            'equity',
            'index',
            'crypto',
            'commodity'
        )
    )
);


CREATE TABLE IF NOT EXISTS market_prices (
    symbol VARCHAR(20) NOT NULL,
    date DATE NOT NULL,

    open DOUBLE PRECISION NOT NULL,
    high DOUBLE PRECISION NOT NULL,
    low DOUBLE PRECISION NOT NULL,
    close DOUBLE PRECISION NOT NULL,
    adj_close DOUBLE PRECISION NOT NULL,

    volume BIGINT,
    dividends DOUBLE PRECISION,
    stock_splits DOUBLE PRECISION,

    PRIMARY KEY (symbol, date),

    FOREIGN KEY (symbol)
        REFERENCES assets(symbol),

    CONSTRAINT valid_volume CHECK (volume >= 0),

    CONSTRAINT valid_ohlc CHECK (
        high >= low
        AND high >= open
        AND high >= close
        AND low <= open
        AND low <= close
    )
);


CREATE INDEX IF NOT EXISTS idx_market_prices_date
    ON market_prices(date);
