import os
import time
import pandas as pd
from datetime import datetime, timezone
from binance.client import Client
from strategy.multi_time_frame_strategy import MultiTimeFrameStrategy

SYMBOL = "BTCUSDT"
QTY = 0.001

API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")

client = Client(API_KEY, API_SECRET)
client.API_URL = "https://testnet.binance.vision/api"

def fetch_klines(symbol, interval, limit=200):
    klines = client.get_klines(
        symbol=symbol,
        interval=interval,
        limit=limit
    )

    df = pd.DataFrame(klines, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "qav", "num_trades",
        "taker_base_vol", "taker_quote_vol", "ignore"
    ])

    df["timestamp"] = pd.to_datetime(df["close_time"], unit="ms", utc=True)
    df.set_index("timestamp", inplace=True)

    return df[["open", "high", "low", "close", "volume"]].astype(float)


def is_candle_closed(df):
    last_ts = df.index[-1]
    return last_ts < datetime.now(timezone.utc)


def run():
    # strategy & position state
    strategy = MultiTimeFrameStrategy()

    position = {
        "is_open": False,
        "entry_price": None,
        "entry_time": None,
    }

    # logging 
    os.makedirs("logging", exist_ok=True)
    trade_log = "logging/live_trades.csv"

    if not os.path.exists(trade_log):
        pd.DataFrame(
            columns=["timestamp", "symbol", "direction", "price", "reason"]
        ).to_csv(trade_log, index=False)

    print("Live trading started (Binance Testnet)")

    while True:
        try:
            # fetch latest candles
            df_15m = fetch_klines(SYMBOL, Client.KLINE_INTERVAL_15MINUTE)
            df_1h = fetch_klines(SYMBOL, Client.KLINE_INTERVAL_1HOUR)

            print("Checked candle at", df_15m.index[-1])

            # ensure last candle - closed
            if not is_candle_closed(df_15m):
                time.sleep(60)
                continue

            # generate signal
            signal = strategy.generate_signal(
                df_15m=df_15m,
                df_1h=df_1h,
                position=position if position["is_open"] else None,
            )

            if signal is None:
                time.sleep(60)
                continue

            # buy
            if signal["signal"] == "BUY" and not position["is_open"]:
                order = client.create_order(
                    symbol=SYMBOL,
                    side=Client.SIDE_BUY,
                    type=Client.ORDER_TYPE_MARKET,
                    quantity=QTY,
                )

                fill_price = float(order["fills"][0]["price"])

                position = {
                    "is_open": True,
                    "entry_price": fill_price,
                    "entry_time": signal["timestamp"],
                }

                pd.DataFrame([{
                    "timestamp": signal["timestamp"],
                    "symbol": SYMBOL,
                    "direction": "BUY",
                    "price": fill_price,
                    "reason": signal["reason"],
                }]).to_csv(trade_log, mode="a", header=False, index=False)

                print("BUY executed at", fill_price)

            # exit
            elif signal["signal"] == "EXIT" and position["is_open"]:
                order = client.create_order(
                    symbol=SYMBOL,
                    side=Client.SIDE_SELL,
                    type=Client.ORDER_TYPE_MARKET,
                    quantity=QTY,
                )

                fill_price = float(order["fills"][0]["price"])

                pd.DataFrame([{
                    "timestamp": signal["timestamp"],
                    "symbol": SYMBOL,
                    "direction": "EXIT",
                    "price": fill_price,
                    "reason": signal["reason"],
                }]).to_csv(trade_log, mode="a", header=False, index=False)

                position = {
                    "is_open": False,
                    "entry_price": None,
                    "entry_time": None,
                }

                print("EXIT executed at", fill_price)

            time.sleep(60)

        except Exception as e:
            print("Error:", e)
            time.sleep(30)


if __name__ == "__main__":
    run()
