@echo off
REM Startup script for Neon Chat Bot (Windows)

echo.
echo ========================================
echo   Neon Chat Bot - Startup Script
echo ========================================
echo.

REM Check if we're in the right directory
if not exist "README.md" (
    echo Error: Please run this script from the project root directory
    pause
    exit /b 1
)

REM Check/Create virtual environment at project root
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment from project root
call .venv\Scripts\activate.bat

REM Start backend
echo Starting Backend...
cd backend

REM Install requirements if needed
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo Installing Python dependencies...
    pip install -r requirements.txt
)

REM Check if .env exists
if not exist ".env" (
    if exist ".env.example" (
        copy .env.example .env
        echo Created .env file from example (please update with your API key)
    )
) else (
    echo .env file found
)

REM Start backend in a new window
echo Starting Flask backend...
start "Neon Chat Bot - Backend" python run.py

REM Wait for backend to start
timeout /t 3 /nobreak

REM Start frontend in a new window
echo.
echo Starting Frontend...
cd ..\frontend

if not exist "node_modules" (
    echo Installing Node modules...
    call npm install
)

echo Starting React development server...
start "Neon Chat Bot - Frontend" cmd /k npm start

echo.
echo ========================================
echo Neon Chat Bot is starting!
echo ========================================
echo.
echo Frontend:  http://localhost:3000
echo Backend:   http://localhost:5000
echo.
echo Note: Two new windows have been opened for the backend and frontend.
echo Close both windows to stop the servers.
echo.
pause
