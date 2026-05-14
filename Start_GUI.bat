@echo off
echo ========================================
echo    ShareAgent Pro - Indian Stock Monitor
echo ========================================
echo.
echo Starting GUI...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "cd '%~dp0'; & 'c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe' gui.py"
echo.
echo GUI closed.
pause