@echo off
title UP LINANG Portal - Presentation Launcher
color 0A

echo ============================================================
echo   UP LINANG PORTAL - LOCAL PRESENTATION LAUNCHER
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3 is not installed or not in PATH.
    echo Please install Python 3 from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

REM Create virtual environment if it does not exist
if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Setting up virtual environment...
    python -m venv .venv
)

echo [2/3] Checking dependencies...
".venv\Scripts\python.exe" -c "import django, PIL" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages ^(Django, Pillow, openpyxl^)...
    ".venv\Scripts\pip.exe" install --quiet -r requirements.txt
)

echo [3/3] Starting UP LINANG Portal on http://127.0.0.1:8000/ ...
echo.
echo   - Homepage:       http://127.0.0.1:8000/
echo   - Control Center: http://127.0.0.1:8000/control-center/
echo   - CMS Cards:      http://127.0.0.1:8000/cms/schedule-cards/
echo.
echo Keep this window open while presenting. Press Ctrl+C to stop.
echo ============================================================

REM Open browser after a short delay
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8000/"

".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
pause
