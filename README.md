# ShareAgent - Intraday Trend Prediction

## 🚀 Quick Start (Super Simple!)

### Method 1: Double-Click Batch Files (Easiest!)

1. **To get predictions**: Double-click `Predict_AAPL.bat`
2. **To train the model**: Double-click `Train_AAPL.bat`

That's it! The batch files will run everything automatically.

### Method 2: PowerShell Script

Run `Run_ShareAgent.ps1` with parameters:

```powershell
# Get prediction for AAPL
.\Run_ShareAgent.ps1

# Train model for AAPL
.\Run_ShareAgent.ps1 -Action train

# Train model for Microsoft
.\Run_ShareAgent.ps1 -Action train -Ticker MSFT -Period 30d
```

### Method 3: Manual Command (Advanced)

If you want to run manually:

```powershell
# Predict next direction
powershell -NoProfile -ExecutionPolicy Bypass -Command "cd 'c:\Users\jaipr\OneDrive\Desktop\Agent\ShareAgent'; & 'c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe' main.py --ticker AAPL --predict --period 7d"

# Train new model
powershell -NoProfile -ExecutionPolicy Bypass -Command "cd 'c:\Users\jaipr\OneDrive\Desktop\Agent\ShareAgent'; & 'c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe' main.py --ticker AAPL --train --period 7d"
```

## 📊 What It Does

- **Predicts**: Next 15-minute bar direction (UP or DOWN)
- **Based on**: 27 technical indicators + candlestick patterns
- **Current Model**: Trained on AAPL data

## 📁 Files You Need

- `Predict_AAPL.bat` - Double-click for instant prediction
- `Train_AAPL.bat` - Double-click to retrain model
- `Run_ShareAgent.ps1` - Flexible PowerShell script
- `share_agent_model.joblib` - The trained AI model

## 🎯 Sample Output

```
Loading model from share_agent_model.joblib...
Predicted next bar direction: DOWN (probability of UP: 0.315)
```

## ⚙️ Customization

- Change ticker: Edit the batch file or use `-Ticker MSFT`
- Change time period: Use `-Period 30d` for more data
- Change interval: Edit `main.py` for different timeframes

## 📈 Technical Details

**Features Used:**
- RSI, MACD, Bollinger Bands
- Stochastic Oscillator, ATR
- Moving Averages, ADX
- Candlestick patterns (Hammer, Doji, Engulfing)

**Algorithm:** Random Forest Classifier
**Data Source:** Yahoo Finance (yfinance library)
