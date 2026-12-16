@echo off
REM ============================================================
REM  Local AI Assistant - Start FastAPI Backend
REM ============================================================

echo.
echo  =========================================================
echo   LOCAL AI ASSISTANT - BACKEND
echo  =========================================================
echo.

REM --- Activate venv ---
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo [OK] Virtual environment activated.
) else (
    echo [WARNING] Virtual environment not found. Run setup.bat first.
    echo           Trying system Python...
)

REM --- Check if port 8000 is free ---
netstat -ano | findstr ":8000" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [WARNING] Port 8000 appears to be in use.
    echo           Stop any existing backend process or change BACKEND_PORT in .env
)

echo [INFO] Starting FastAPI backend on http://127.0.0.1:8000
echo [INFO] API Docs available at: http://127.0.0.1:8000/docs
echo [INFO] Press Ctrl+C to stop.
echo.

REM --- Start backend ---
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload

echo.
echo [INFO] Backend stopped.
pause
