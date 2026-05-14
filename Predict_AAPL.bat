@echo off
echo ========================================
echo    ShareAgent - Intraday Prediction
echo ========================================
echo.
echo Getting current prediction for AAPL...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "cd '%~dp0'; & 'c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe' main.py --ticker AAPL --predict --period 7d"
echo.
echo ========================================
echo Prediction complete!
echo ========================================
timeout /t 5 >nul