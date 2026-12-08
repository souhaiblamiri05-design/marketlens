
ASSET_METADATA = {
    "AAPL": ("Apple", "equity", "USD"),
    "MSFT": ("Microsoft", "equity", "USD"),
    "NVDA": ("NVIDIA", "equity", "USD"),
    "GOOGL": ("Alphabet", "equity", "USD"),
    "AMZN": ("Amazon", "equity", "USD"),
    "^GSPC": ("S&P 500", "index", "USD"),
    "^IXIC": ("NASDAQ Composite", "index", "USD"),
    "^GDAXI": ("DAX", "index", "EUR"),
    "BTC-USD": ("Bitcoin", "crypto", "USD"),
    "ETH-USD": ("Ethereum", "crypto", "USD"),
    "GC=F": ("Gold Futures", "commodity", "USD"),
    "CL=F": ("Crude Oil Futures", "commodity", "USD")
}

ASSETS = {
    symbol: metadata[0]
    for symbol, metadata in ASSET_METADATA.items()
}

DEFAULT_PERIOD = "5y"
DEFAULT_INTERVAL = "1d"
