# Installation Guide (Windows)

## Step 1 — Install Python

1. Go to [python.org/downloads](https://www.python.org/downloads/)
2. Download Python **3.11** or higher
3. Run the installer
4. **Check the box "Add Python to PATH"** before clicking Install
5. Verify: open Command Prompt and run `python --version`

---

## Step 2 — Install Ollama

1. Go to [ollama.ai](https://ollama.ai)
2. Click Download and run the Windows installer
3. After installation, Ollama runs as a background service
4. Verify: open Command Prompt and run `ollama --version`

---

## Step 3 — Pull AI Models

Open Command Prompt and run:

```cmd
ollama pull llama3
```

This downloads Llama 3 (~4.7 GB). For Mistral:

```cmd
ollama pull mistral
```

Verify installed models:

```cmd
ollama list
```

---

## Step 4 — Get the Project

If you received it as a ZIP, extract it to a folder.  
If cloning from Git:

```cmd
git clone <repository-url>
cd local-ai-assistant
```

---

## Step 5 — Run Setup

Double-click `setup.bat` or run from Command Prompt:

```cmd
cd "path\to\local-ai-assistant"
setup.bat
```

The setup script will:
- Check Python installation
- Create a virtual environment (`venv\`)
- Install all Python dependencies
- Create `.env` from `.env.example`
- Create required directories
- Initialise the SQLite database

---

## Step 6 — Configure Environment (Optional)

Open `.env` in Notepad and review settings:

```env
OLLAMA_BASE_URL=http://localhost:11434    # Ollama server URL
OLLAMA_DEFAULT_MODEL=llama3              # Default model
CIA_MODE=mock                            # mock or live
SEARCH_MODE=mock                         # mock or live
```

No changes are required to run in demo mode.

---

## Step 7 — Start the Application

**Start Ollama** (if not already running):

```cmd
ollama serve
```

**Start the backend** (Terminal 1):

```cmd
start_backend.bat
```

You should see: `Uvicorn running on http://127.0.0.1:8000`

**Start the frontend** (Terminal 2):

```cmd
start_frontend.bat
```

Your browser will open at **http://localhost:8501**

---

## Troubleshooting

### "python is not recognized"
Python is not in PATH. Reinstall Python and check "Add to PATH".

### "ollama is not recognized"
Ollama installation did not add itself to PATH. Restart your computer and try again.

### "Port 8000 already in use"
Another process is using port 8000. Change `BACKEND_PORT=8001` in `.env` and update `BACKEND_URL` in `frontend/api_client.py`.

### Model download is slow
Llama 3 is ~4.7 GB. Run the pull command on a fast connection and wait — it only downloads once.

### "Module not found" errors
Make sure you activated the virtual environment: `venv\Scripts\activate.bat`

### Database errors on startup
Delete `data\db\assistant.db` and restart the backend — it will recreate automatically.

---

## Manual Installation (without setup.bat)

```cmd
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
copy .env.example .env
mkdir data\db
python -c "from database.database import init_db; init_db()"
```
