@echo off
echo ================================================
echo Task Loop - Windows Setup Script
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo X Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo √ Python found
python --version
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
call venv\Scripts\activate.bat

echo √ Virtual environment created and activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo ================================================
echo √ Setup completed successfully!
echo ================================================
echo.
echo To start the application:
echo   1. Activate virtual environment: venv\Scripts\activate
echo   2. Run: python app.py
echo.
echo Or use Docker:
echo   1. Build: docker build -t task-loop .
echo   2. Run: docker run -p 5000:5000 -v %cd%/data:/app/data task-loop
echo.
pause
