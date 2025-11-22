@echo off
REM Fix for react-scripts not found error
REM This installs all missing npm dependencies

echo.
echo Installing npm dependencies...
echo.

cd /d d:\Projects\Python\chat_test\frontend

REM Install all dependencies
echo Installing core packages...
call npm install react react-dom react-router-dom axios zustand

REM Install dev dependencies
echo Installing dev packages...
call npm install --save-dev react-scripts tailwindcss postcss autoprefixer

REM Install additional packages
echo Installing additional packages...
call npm install react-icons react-markdown react-toastify

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo You can now run: npm start
echo.
pause
