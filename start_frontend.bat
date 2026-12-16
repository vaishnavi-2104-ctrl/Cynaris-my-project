@echo off
REM ============================================================
REM  Local AI Assistant - Start Streamlit Frontend
REM ============================================================

echo.
echo  =========================================================
echo   LOCAL AI ASSISTANT - FRONTEND
echo  =========================================================
echo.

REM --- Activate venv ---
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo [OK] Virtual environment activated.
) else (
    echo [WARNING] Virtual environment not found. Run setup.bat first.
)

echo [INFO] Starting Streamlit frontend on http://localhost:8501
echo [INFO] The browser should open automatically.
echo [INFO] Make sure the backend is running (start_backend.bat)
echo [INFO] Press Ctrl+C to stop.
echo.

REM --- Start frontend ---
python -m streamlit run frontend\app.py --server.port 8501 --server.address localhost

echo.
echo [INFO] Frontend stopped.
pause
