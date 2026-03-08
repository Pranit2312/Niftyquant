INITIAL_CAPITAL = 100000

# Broker mode
BROKER = "paper"   # paper or zerodha

# Zerodha credentials
ZERODHA_API_KEY = "YOUR_API_KEY"
ZERODHA_ACCESS_TOKEN = "YOUR_ACCESS_TOKEN"

STOCKS = [
    "RELIANCE.NS",
    "TCS.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
    "INFY.NS"
]

FEATURES = [
    'RSI','EMA20','EMA50','SMA20',
    'MACD','MACD_signal','BB_high',
    'BB_low','Volatility'
]

START_DATE = "2015-01-01"

MAX_POSITION_PER_STOCK = 0.2
MAX_PORTFOLIO_EXPOSURE = 0.6
KELLY_CAP = 0.25

MONTHLY_RETRAIN = True