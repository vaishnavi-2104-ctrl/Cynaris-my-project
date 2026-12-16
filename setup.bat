@echo off
REM ============================================================
REM  Local AI Assistant - Windows Setup Script
REM ============================================================

echo.
echo  =========================================================
echo   LOCAL AI ASSISTANT - SETUP
echo  =========================================================
echo.

REM --- Check Python ---
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo         Download Python 3.11+ from: https://www.python.org/downloads/
    echo         IMPORTANT: Check "Add Python to PATH" during installation.
    pause
    exit /b 1
)
echo [OK] Python found:
python --version

REM --- Check pip ---
pip --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] pip not found. Run: python -m ensurepip --upgrade
    pause
    exit /b 1
)
echo [OK] pip found.

REM --- Create virtual environment ---
if not exist "venv" (
    echo.
    echo [STEP] Creating virtual environment...
    python -m venv venv
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created.
) else (
    echo [OK] Virtual environment already exists.
)

REM --- Activate venv ---
echo.
echo [STEP] Activating virtual environment...
call venv\Scripts\activate.bat

REM --- Upgrade pip ---
echo [STEP] Upgrading pip...
python -m pip install --upgrade pip --quiet

REM --- Install dependencies ---
echo.
echo [STEP] Installing dependencies (this may take a few minutes)...
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to install dependencies.
    echo         Check requirements.txt and your internet connection.
    pause
    exit /b 1
)
echo [OK] Dependencies installed.

REM --- Create .env from example ---
if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo [OK] Created .env from .env.example
        echo [NOTE] Edit .env to configure CIA_API_KEY and other settings.
    )
) else (
    echo [OK] .env already exists.
)

REM --- Create directories ---
echo [STEP] Creating required directories...
if not exist "data\db" mkdir data\db
if not exist "logs" mkdir logs
echo [OK] Directories ready.

REM --- Initialize database ---
echo.
echo [STEP] Initializing database...
python -c "from database.database import init_db; init_db(); print('[OK] Database initialized.')"
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Database initialization failed. It will be created on first run.
)

REM --- Check Ollama ---
echo.
echo [STEP] Checking Ollama...
ollama --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Ollama not found in PATH.
    echo.
    echo   To install Ollama:
    echo   1. Visit https://ollama.ai
    echo   2. Download and install the Windows installer
    echo   3. Run: ollama serve
    echo   4. Then pull a model: ollama pull llama3
    echo                     or: ollama pull mistral
) else (
    echo [OK] Ollama found:
    ollama --version
    echo.
    echo [TIP] Pull supported models:
    echo       ollama pull llama3
    echo       ollama pull mistral
)

echo.
echo  =========================================================
echo   SETUP COMPLETE
echo  =========================================================
echo.
echo  Next steps:
echo  1. Start the backend:   start_backend.bat
echo  2. Start the frontend:  start_frontend.bat (in a new window)
echo  3. Open your browser:   http://localhost:8501
echo.
echo  If Ollama is not installed, complete that step first.
echo  Docs: docs\INSTALLATION_GUIDE.md
echo.
pause
