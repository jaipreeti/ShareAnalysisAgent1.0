# ShareAgent Pro - Indian Stock Monitor

A continuous monitoring agent for Indian shares that analyzes technical indicators
and provides real-time alerts for strong up/down signals.

## 🚀 Quick Start (Super Simple!)

### Step 1: Train the Model (Do this first!)
**Double-click `Train_Indian_Model.bat`** - This trains the AI on Indian stocks (takes 2-3 minutes)

### Step 2: Start Monitoring
**Double-click `Start_GUI.bat`** - Launches the monitoring interface

### Step 3: Start Watching
- Click "▶️ Start Monitoring" in the GUI
- The agent will analyze 40+ Indian stocks every 5 minutes
- Strong signals will appear in the alerts panel
- Desktop notifications will pop up for important alerts

## 📁 Files You Need

### Batch Files (Double-click these!)
- `Train_Indian_Model.bat` - Train AI model on Indian stocks
- `Start_GUI.bat` - Launch the monitoring interface

### Python Files (Advanced users)
- `gui.py` - Main GUI application
- `monitor.py` - Stock monitoring engine
- `train_indian.py` - Model training script

## 🎯 What It Monitors

**40 Major Indian Stocks:**
RELIANCE, TCS, HDFCBANK, ICICIBANK, INFY, HINDUNILVR, ITC, KOTAKBANK, LT, AXISBANK,
MARUTI, BAJFINANCE, BAJAJ-AUTO, HCLTECH, WIPRO, BHARTIARTL, ADANIPORTS, ADANIGREEN,
ADANITRANS, ULTRACEMCO, ASIANPAINT, NESTLEIND, TITAN, BAJAJFINSV, SHREECEM,
GRASIM, HEROMOTOCO, CIPLA, DRREDDY, SUNPHARMA, NTPC, POWERGRID, ONGC, COALINDIA, GAIL,
JSWSTEEL, TATASTEEL, HINDALCO, VEDL, JINDALSTEL

## 📊 Technical Analysis

**27 Indicators Used:**
- RSI, MACD, Bollinger Bands
- Stochastic Oscillator, ATR
- Moving Averages (SMA, EMA), ADX
- Candlestick Patterns (Hammer, Doji, Engulfing)
- Volume Indicators (OBV)

## ⚙️ Settings

- **Alert Threshold**: 0.7 (70% confidence required for alerts)
- **Analysis Interval**: Every 2 minutes
- **Stocks Monitored**: 140+ major and mid-cap Indian stocks (NSE)
- **Signal Types**: STRONG (>80% confidence) or MODERATE (70-80%)

## 🎨 GUI Features

- **Real-time Alerts**: Live feed of trading signals
- **High Chance Up Stocks**: Sorted list of stocks with highest UP probability
- **Strong Trend Stocks**: Stocks with >1% potential gain/loss based on current trends
- **Agent Analysis**: Moderate conviction stocks with promising technical setups (multi-indicator analysis)
- **Statistics Panel**: Shows monitoring status and counts
- **Desktop Notifications**: Pops up for important alerts
- **Configurable Thresholds**: Adjust sensitivity
- **Model Retraining**: Update AI with fresh data

## 🤖 Agent Analysis

The Agent Analysis section identifies stocks with **moderate conviction** that show promising technical setups and are likely to have directional momentum. It uses a sophisticated multi-factor analysis including:

- **Extreme RSI levels** (>85 or <15)
- **Volume spikes** (3x average volume)
- **Momentum patterns** (4+ consecutive moves)
- **Bollinger Band squeezes**
- **MACD convergence/divergence**
- **ADX trend strength** (>40)
- **OBV volume confirmation**
- **Candlestick patterns** (Three White Soldiers/Three Black Crows)

Only stocks scoring **90%+ confidence** across these factors appear in this section. These are the "sure thing" picks that combine technical analysis with market psychology.

## 📈 Sample Agent Analysis Output

```
1. 🚀 RELIANCE — STRONG UP | Confidence: 95/100
   Price: ₹2,450.50 | Change: +2.3%
   Reasons: Extreme overbought RSI, Massive volume spike, Strong upward momentum

2. 💥 TCS — STRONG DOWN | Confidence: 92/100
   Price: ₹3,120.75 | Change: -1.8%
   Reasons: Three black crows pattern, Strong ADX trend, OBV volume confirmation
```

## 🔧 Advanced Usage

### Command Line Training
```bash
python main.py --train-indian
```

### Manual Stock Analysis
```bash
python main.py --ticker RELIANCE.NS --predict
```

### Custom Monitoring
```bash
python gui.py  # Launch GUI
```

## ⚠️ Important Notes

- **Market Hours**: Best results during Indian market hours (9:15 AM - 3:30 PM IST)
- **Internet Required**: Needs stable connection for data fetching
- **First Time**: Always train the model before monitoring
- **Performance**: May take 2-3 minutes to analyze all stocks initially

## 🎯 Alert Types

- **🟢 UP Signal**: Strong bullish indication
- **🔴 DOWN Signal**: Strong bearish indication
- **💪 STRONG**: High confidence (>80%)
- **🤔 MODERATE**: Medium confidence (70-80%)

## 🔄 How It Works

1. **Data Collection**: Downloads 15-minute OHLC data for all stocks
2. **Feature Engineering**: Calculates 27 technical indicators
3. **AI Analysis**: Random Forest model predicts next bar direction
4. **Signal Generation**: Alerts when confidence exceeds threshold
5. **Continuous Loop**: Repeats every 5 minutes during market hours

## 📊 Model Performance

- **Accuracy**: ~50% (directional prediction is challenging!)
- **Focus**: High-confidence signals only
- **Training Data**: 30 days of historical data per stock

---

**Ready to start monitoring? Double-click `Train_Indian_Model.bat` first, then `Start_GUI.bat`!**