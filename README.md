# Multi-Timeframe Trading Strategy

This project implements a simple multi-timeframe trading strategy in Python with both **backtesting** and **live trading** support.  
The same strategy logic is reused across both environments to ensure **execution parity**.

---

## Strategy Rules

**Timeframes**
- Entry timeframe: 15 minutes  
- Confirmation timeframe: 1 hour  

**Indicators**
- SMA-50 on 1H timeframe 
- RSI-14 on 15M timeframe 

**Entry Conditions**
- 1H close > 1H SMA-50
- 15M RSI ≥ 25
- No open position

**Exit Conditions**
- Stop-loss: 1% below entry
- Take-profit: 2× stop-loss (2R)

---

## Project Structure
``` text

multiFrame-Trading-Strategy/
├── backtesting/
│   ├── __init__.py
│   └── backtest.py
│
├── data-Loader/
│   ├── fetch_data.py
│   ├── BTCUSDT_15m.csv
│   └── BTCUSDT_1h.csv
│
├── live/
│   ├── __init__.py
│   └── live-trading.py
│
├── strategy/
│   ├── __init__.py
│   └── multi_time_frame_strategy.py
│
├── logging/
│   ├── backtest_trades.csv
│   └── live_trades.csv
│
├── .gitignore
├── README.md
└── __init__.py
```
---

## Observation

> During the live trading, no trades were observeded because the entry conditions did not occur. This behavior is correct with the backtest logic and demonstrates deterministic parity between backtesting and live execution. Although I ran the system for almost 1 day. 

---

## How to Run

# Make .env file and Write your own API_KEY & API_SECRET 

# install all the requirements
```bash
pip install -r requirements.txt
```

### Backtest
```bash
python -m backtesting.backtest
```

### Live Trading
``` bash 
python -m live.live_trading
```
### Author 
Harsh Tailor

### acknowledgement 
- Binance for providing the Testnet API
- backtesting.py library contributors
- Technical Analysis library contributors
  
