@echo off
title All Problem One Solution
color 0B
echo ==================================================================
echo   ALL PROBLEM ONE SOLUTION - CIVIC GRIEVANCE REDRESSAL
echo ==================================================================
echo.
echo Starting application server...
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python was not found in your system PATH!
    echo Please ensure Python 3.10 or higher is installed.
    pause
    exit /b 1
)

echo.
echo Server is starting on http://127.0.0.1:8000 ...
echo Your web browser will open automatically in a moment.
echo (Leave this window open while using the app. Close it to stop.)
echo ==================================================================
echo.

python run.py
pause
