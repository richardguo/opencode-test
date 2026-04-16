@echo off
echo Starting AI Knowledge Base System...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import requests, bs4, yaml" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing requirements...
    pip install -r requirements.txt
)

REM Check if .env file exists
if not exist .env (
    echo Warning: .env file not found
    echo Please copy .env.example to .env and set your DEEPSEEK_API_KEY
    pause
    exit /b 1
)

REM Run the system
echo Choose mode:
echo 1. Immediate run (run once)
echo 2. Scheduled run (daily at 10:00 AM)
echo.
set /p mode="Select mode (1 or 2): "

if "%mode%"=="1" (
    echo Running in immediate mode...
    python main.py --mode immediate
) else if "%mode%"=="2" (
    echo Running in scheduled mode...
    python main.py --mode scheduled
) else (
    echo Invalid choice
    pause
    exit /b 1
)

echo.
echo Process completed.
pause