@echo off
echo ========================================
echo    ShareAgent - Training Model
echo ========================================
echo.
echo Training model for AAPL (this may take a minute)...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "cd '%~dp0'; & 'c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe' main.py --ticker AAPL --train --period 7d"
echo.
echo ========================================
echo Training complete!
echo ========================================
timeout /t 5 >nul