import pandas as pd
import ta

def create_features(file):

    df = pd.read_csv(file)

    # Clean column names
    df.columns = df.columns.str.strip()

    # Convert numeric columns safely
    numeric_cols = ['Open','High','Low','Close','Volume']

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Convert Date column
    df['Date'] = pd.to_datetime(df['Date'])

    # Drop missing rows
    df.dropna(inplace=True)

    # Returns
    df['Return'] = df['Close'].pct_change()

    # RSI
    df['RSI'] = ta.momentum.RSIIndicator(df['Close']).rsi()

    # EMA
    df['EMA20'] = ta.trend.EMAIndicator(df['Close'], 20).ema_indicator()
    df['EMA50'] = ta.trend.EMAIndicator(df['Close'], 50).ema_indicator()

    # SMA
    df['SMA20'] = df['Close'].rolling(20).mean()

    # MACD
    macd = ta.trend.MACD(df['Close'])

    df['MACD'] = macd.macd()
    df['MACD_signal'] = macd.macd_signal()

    # Bollinger Bands
    bb = ta.volatility.BollingerBands(df['Close'])

    df['BB_high'] = bb.bollinger_hband()
    df['BB_low'] = bb.bollinger_lband()

    # Volatility
    df['Volatility'] = df['Return'].rolling(10).std()

    # Target variable
    df['Target'] = (df['Return'].shift(-1) > 0).astype(int)

    df.dropna(inplace=True)

    return df