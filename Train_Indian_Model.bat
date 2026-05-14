@echo off
echo ========================================
echo    ShareAgent Pro - Training Model
echo ========================================
echo.
echo Training AI model on Indian stocks...
echo This may take 5-10 minutes...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "cd '%~dp0'; & 'c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe' train_indian.py"
echo.
echo ========================================
echo Training complete!
echo ========================================
echo.
echo You can now start monitoring by running Start_GUI.bat
echo.
pause