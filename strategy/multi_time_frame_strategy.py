import pandas as pd

class MultiTimeFrameStrategy:
    def __init__(
        self,
        rsi_period=14,
        sma_period=50,
        rsi_entry_level=25,     
        stop_loss_pct=0.01,
        reward_multiple=2.0,
    ):
        self.rsi_period = rsi_period
        self.sma_period = sma_period
        self.rsi_entry_level = rsi_entry_level
        self.stop_loss_pct = stop_loss_pct
        self.reward_multiple = reward_multiple

    def calculate_rsi(self, close, period):
        delta = close.diff()
        gain = delta.clip(lower=0).rolling(period).mean()
        loss = -delta.clip(upper=0).rolling(period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))

    def generate_signal(self, df_15m, df_1h, position):

        # check for enough data
        if len(df_1h) < self.sma_period or len(df_15m) < self.rsi_period + 1:
            return None

        # HTF
        df_1h = df_1h.copy()
        df_1h["SMA50"] = df_1h["close"].rolling(self.sma_period).mean()

        last_1h = df_1h.iloc[-1]

        # HTF
        if last_1h["close"] <= last_1h["SMA50"]:
            return None

        # LTF
        df_15m = df_15m.copy()
        df_15m["RSI"] = self.calculate_rsi(
            df_15m["close"], self.rsi_period
        )

        last_15m = df_15m.iloc[-1]

        # entry 
        if not position or not position["is_open"]:

            if last_15m["RSI"] >= self.rsi_entry_level:
                return {
                    "signal": "BUY",
                    "price": last_15m["close"],
                    "timestamp": last_15m.name,
                    "reason": f"HTF bullish + RSI >= {self.rsi_entry_level}",
                }
            return None

        # exit
        entry_price = position["entry_price"]
        price = last_15m["close"]

        stop_price = entry_price * (1 - self.stop_loss_pct)
        target_price = entry_price * (
            1 + self.reward_multiple * self.stop_loss_pct
        )

        if price <= stop_price:
            return {
                "signal": "EXIT",
                "price": price,
                "timestamp": last_15m.name,
                "reason": "Stop loss hit",
            }

        if price >= target_price:
            return {
                "signal": "EXIT",
                "price": price,
                "timestamp": last_15m.name,
                "reason": "Take profit hit",
            }

        return None
