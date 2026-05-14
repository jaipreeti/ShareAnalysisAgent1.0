# ShareAgent - Intraday Trend Prediction Agent

## ✅ Agent Status: Ready

The intraday trend prediction agent is now **fully trained and operational**.

### Model Details
- **Model File**: `share_agent_model.joblib`
- **Training Data**: AAPL 15-minute bars (7 days)
- **Algorithm**: Random Forest Classifier
- **Features**: 27 technical indicators + candlestick patterns

### Quick Start

#### Train on a new ticker
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command "cd 'c:\Users\jaipr\OneDrive\Desktop\Agent\ShareAgent'; & 'c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe' main.py --ticker MSFT --train --period 30d"
```

#### Predict next intraday direction
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command "cd 'c:\Users\jaipr\OneDrive\Desktop\Agent\ShareAgent'; & 'c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe' main.py --ticker AAPL --predict --period 7d"
```

#### Sample Output
```
Loading model from share_agent_model.joblib...
Predicted next bar direction: DOWN (probability of UP: 0.315)
```

### Technical Indicators Used
1. **Momentum**: RSI (14), MACD, Stochastic %K/%D
2. **Volatility**: ATR (14), Bollinger Bands
3. **Trend**: SMA (10), EMA (20), ADX (14)
4. **Volume**: OBV
5. **Candlestick Patterns**: Bullish/Bearish Engulfing, Doji, Hammer, Shooting Star

### Current Prediction (AAPL)
- **Direction**: DOWN
- **Confidence**: 68.5% (probability of UP: 31.5%)
- **Updated**: 2026-05-14

### Usage Tips
- Use `--period 30d` or `--period 7d` to adjust historical lookback
- Use `--interval 5m`, `--interval 15m`, or `--interval 1h` for different timeframes
- Model improves with more diverse training data
- Real trading requires additional risk management and backtesting

### Next Steps
- Train on different tickers (MSFT, GOOGL, TSLA, etc.)
- Integrate with live trading API
- Add backtesting framework
- Implement position sizing and stop-loss logic
