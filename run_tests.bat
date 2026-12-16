@echo off
REM ============================================================
REM  Local AI Assistant - Run Test Suite
REM ============================================================

echo.
echo  =========================================================
echo   LOCAL AI ASSISTANT - RUNNING TESTS
echo  =========================================================
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo [INFO] Running pytest with verbose output...
echo.

python -m pytest tests/ -v --tb=short --no-header 2>&1

echo.
echo [INFO] Test run complete.
pause
