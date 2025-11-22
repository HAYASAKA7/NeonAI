@echo off
REM ========================================
REM   Fix react-scripts not found error
REM   Simply run this file to install npm packages
REM ========================================

echo.
echo ========================================
echo   Installing Frontend Dependencies
echo ========================================
echo.

REM Change to frontend directory
cd /d "%~dp0"

REM Check if npm is available
where npm >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: npm not found!
    echo Please install Node.js from https://nodejs.org/
    echo Then run this script again.
    pause
    exit /b 1
)

echo Current directory: %cd%
echo.

REM Install dependencies
echo Installing npm packages (this may take 2-3 minutes)...
echo.

npm install

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo   SUCCESS!
    echo ========================================
    echo.
    echo npm dependencies have been installed.
    echo.
    echo You can now run:
    echo   npm start
    echo.
    echo The React app will start on http://localhost:3000
    echo.
) else (
    echo.
    echo ========================================
    echo   ERROR!
    echo ========================================
    echo.
    echo npm install failed. Check error messages above.
    echo.
)

pause
