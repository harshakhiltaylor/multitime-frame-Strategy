from binance.client import Client
import pandas as pd
import os

API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")

client = Client(API_KEY, API_SECRET)
SYMBOL = "BTCUSDT"
LIMIT = 1000

def fetch_klines(interval):
    klines = client.get_klines(
        symbol=SYMBOL,
        interval=interval,
        limit=LIMIT
    )

    df = pd.DataFrame(klines, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "qav", "num_trades", "taker_base_vol",
        "taker_quote_vol", "ignore"
    ])

    df["timestamp"] = pd.to_datetime(df["close_time"], unit="ms")
    df.set_index("timestamp", inplace=True)

    df = df[["open", "high", "low", "close", "volume"]]
    df = df.astype(float)

    return df


df_15m = fetch_klines(Client.KLINE_INTERVAL_15MINUTE)
df_1h = fetch_klines(Client.KLINE_INTERVAL_1HOUR)

df_15m.to_csv("data-Loader/BTCUSDT_15m.csv")
df_1h.to_csv("data-Loader/BTCUSDT_1h.csv")

print("Historical data saved.")
