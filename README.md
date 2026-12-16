# 🤖 Local AI Assistant
### Your Private AI Workspace Powered by Ollama

An AI/ML internship capstone project — a fully functional, locally-running AI assistant with chat, memory, tool calling, and career guidance. No paid cloud APIs required.

---

## ✨ Features

| Feature | Description |
|---|---|
| 💬 **Intelligent Chat** | Conversational AI with Llama 3 and Mistral via Ollama |
| 🧠 **Dual Memory** | Short-term (session) + long-term persistent SQLite memory |
| 🔧 **Tool Calling** | Calculator, DateTime, Career Guidance, Web Search, Memory Retrieval |
| 🎯 **CIA Integration** | Career Intelligence Assistant — paths, skill gaps, internships, resume analysis |
| 📝 **Custom Prompts** | Configurable system prompt per session |
| 📜 **Chat History** | Persistent conversation storage and retrieval |
| ⚙️ **Model Switching** | Select between installed Ollama models from the UI |
| 🖥️ **Professional UI** | Streamlit frontend with dark theme and responsive layout |
| 🔌 **REST API** | FastAPI backend with Swagger docs at `/docs` |

---

## 🛠️ Technology Stack

**Backend:** Python 3.11+, FastAPI, Uvicorn, Pydantic  
**AI:** Ollama, Llama 3, Mistral  
**Frontend:** Streamlit  
**Database:** SQLite, SQLAlchemy  
**Testing:** Pytest, FastAPI TestClient  

---

## 📁 Folder Structure

```
local-ai-assistant/
├── backend/                  # FastAPI application
│   ├── app.py                # Main FastAPI app
│   ├── api/routes/           # Route handlers (chat, models, memory, career, settings, tools)
│   ├── schemas/              # Pydantic request/response schemas
│   └── core/                 # Middleware
├── ai_engine/                # Ollama integration
│   ├── ollama_client.py      # HTTP client for Ollama API
│   ├── model_manager.py      # Model selection and status
│   └── prompt_manager.py     # System prompt builder
├── memory/                   # Memory management
│   ├── short_term.py         # In-session conversation memory
│   └── long_term.py          # Persistent SQLite-backed memory
├── tools/                    # Tool calling system
│   ├── registry.py           # Tool registry and auto-detection
│   ├── calculator.py         # Safe math evaluator
│   ├── datetime_tool.py      # Date/time tool
│   ├── career_tool.py        # Career guidance tool
│   ├── web_search.py         # Web search (mock/live)
│   └── memory_retrieval.py   # Memory retrieval tool
├── cia_integration/          # CIA Career Intelligence
│   ├── cia_client.py         # CIA API client (mock + live)
│   ├── cia_adapter.py        # Response normaliser
│   └── career_guidance.py    # High-level guidance service
├── database/                 # Database layer
│   ├── models.py             # SQLAlchemy ORM models
│   ├── database.py           # Engine, session, init_db
│   └── crud.py               # CRUD operations
├── frontend/                 # Streamlit UI
│   ├── app.py                # Main Streamlit entry point
│   ├── api_client.py         # Backend API client
│   ├── styles.py             # Custom CSS
│   └── components/           # UI components
├── tests/                    # Pytest test suite
├── docs/                     # Documentation
├── data/db/                  # SQLite database (auto-created)
├── config.py                 # Pydantic settings
├── requirements.txt
├── .env.example
├── setup.bat                 # Windows setup script
├── start_backend.bat
├── start_frontend.bat
└── run_tests.bat
```

---

## ⚡ Quick Start (Windows)

### 1. Prerequisites

- Python 3.11+ — [python.org](https://www.python.org/downloads/)
- Ollama — [ollama.ai](https://ollama.ai)

### 2. Install Ollama and pull a model

```cmd
# After installing Ollama from https://ollama.ai:
ollama serve
# In a new terminal:
ollama pull llama3
# or
ollama pull mistral
```

### 3. Run setup

```cmd
setup.bat
```

### 4. Start the application

**Terminal 1 — Backend:**
```cmd
start_backend.bat
```

**Terminal 2 — Frontend:**
```cmd
start_frontend.bat
```

**Open browser:** http://localhost:8501

---

## ⚙️ Configuration

Copy `.env.example` to `.env` and edit as needed:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_DEFAULT_MODEL=llama3
CIA_MODE=mock          # mock (demo) or live (requires CIA_API_KEY)
SEARCH_MODE=mock       # mock or live (requires SEARCH_API_KEY)
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |
| GET | `/models` | List installed Ollama models |
| POST | `/chat` | Send a chat message |
| GET | `/history` | List conversations |
| DELETE | `/history` | Clear all history |
| GET | `/memory` | Retrieve saved memories |
| POST | `/memory` | Save a memory entry |
| DELETE | `/memory/{id}` | Delete a memory entry |
| POST | `/career-guidance` | Get career guidance |
| GET | `/tools` | List available tools |
| GET | `/settings` | Get application settings |

Swagger UI: **http://localhost:8000/docs**

---

## 🧪 Running Tests

```cmd
run_tests.bat
# or
python -m pytest tests/ -v
```

Tests use mocks — no live Ollama or CIA credentials required.

---

## 🔧 Troubleshooting

**"Ollama is not running"** — Run `ollama serve` in a terminal, keep it running.

**"Model not found"** — Run `ollama pull llama3` or `ollama pull mistral`.

**Backend not reachable** — Make sure `start_backend.bat` is running before starting the frontend.

**Port conflict** — Change `BACKEND_PORT` in `.env` and update `BACKEND_URL` in `frontend/api_client.py`.

---

## 📚 Documentation

- [Installation Guide](docs/INSTALLATION_GUIDE.md)
- [System Architecture](docs/SYSTEM_ARCHITECTURE.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [User Guide](docs/USER_GUIDE.md)
- [Testing Report](docs/TESTING_REPORT.md)

---

## 👩‍💻 Author

AI/ML Internship Capstone Project  
Built with Python, FastAPI, Streamlit, Ollama
