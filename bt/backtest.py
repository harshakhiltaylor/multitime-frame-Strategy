import pandas as pd
import numpy as np
from backtesting import Backtest, Strategy
from strategy.multi_time_frame_strategy import MultiTimeFrameStrategy

# data loading
df = pd.read_csv(
    "data-Loader/BTCUSDT_15m.csv",
    index_col="timestamp",
    parse_dates=True
).sort_index()

df.rename(
    columns={
        "open": "Open",
        "high": "High",
        "low": "Low",
        "close": "Close",
        "volume": "Volume",
    },
    inplace=True,
)

#strategy
class BacktestAdapterStrategy(Strategy):
    def init(self):
        # initializing our strategy
        self.strategy = MultiTimeFrameStrategy(rsi_entry_level=25)

    def next(self):
        df_15m = pd.DataFrame({
            "open": self.data.Open,
            "high": self.data.High,
            "low": self.data.Low,
            "close": self.data.Close,
            "volume": self.data.Volume,
        }, index=self.data.index)

        df_1h = (
            df_15m["close"]
            .resample("1h") 
            .last()
            .to_frame("close")
        )

        signal = self.strategy.generate_signal(
            df_15m=df_15m,
            df_1h=df_1h,
            position=None,
        )

        if signal is None:
            return

        if signal["signal"] == "BUY" and not self.position:
            price = self.data.Close[-1]
            sl = price * (1 - self.strategy.stop_loss_pct)
            tp = price * (1 + self.strategy.reward_multiple * self.strategy.stop_loss_pct)
            self.buy(sl=sl, tp=tp)


# run backtest
bt = Backtest(
    df,
    BacktestAdapterStrategy,
    cash=100000,
    commission=0.001,
)

stats = bt.run()
print(stats)


trades = stats._trades.copy()

trades_df = trades[[
    "EntryTime",
    "ExitTime",
    "EntryPrice",
    "ExitPrice",
    "PnL"
]].rename(columns={
    "EntryTime": "entry_time",
    "ExitTime": "exit_time",
    "EntryPrice": "entry_price",
    "ExitPrice": "exit_price",
    "PnL": "pnl"
})

trades_df.to_csv("logging/backtest_trades.csv", index=False)
