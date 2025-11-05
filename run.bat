@echo off
REM Voice2Text Windows Launcher

echo ====================================
echo Voice2Text - Starting Server
echo ====================================
echo.

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo Warning: Virtual environment not found
    echo Run: python -m venv venv
    echo.
)

REM Run the application
python run.py

pause
