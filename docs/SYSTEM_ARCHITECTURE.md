# System Architecture

## Overview

The application follows a three-layer architecture with clear separation of concerns. Each layer communicates over HTTP, allowing independent development and testing.

```
┌──────────────────────────────────────────────────────────────┐
│                      Streamlit Frontend                       │
│         (frontend/app.py + components + api_client.py)        │
│              http://localhost:8501                            │
└───────────────────────┬──────────────────────────────────────┘
                        │ HTTP REST (port 8000)
┌───────────────────────▼──────────────────────────────────────┐
│                     FastAPI Backend                           │
│            (backend/app.py + api/routes/)                     │
│              http://localhost:8000                            │
│  ┌─────────────┐  ┌─────────────┐  ┌────────────────────┐   │
│  │  Chat Routes │  │ Memory CRUD │  │  Career / Tools    │   │
│  └──────┬──────┘  └──────┬──────┘  └─────────┬──────────┘   │
└─────────┼────────────────┼─────────────────────┼─────────────┘
          │                │                     │
  ┌───────▼──────┐  ┌──────▼──────┐    ┌────────▼──────────┐
  │  AI Engine   │  │  Database   │    │   CIA Integration  │
  │  ollama_     │  │  SQLite via │    │   (mock or live)   │
  │  client.py   │  │  SQLAlchemy │    └───────────────────-┘
  └───────┬──────┘  └─────────────┘
          │ HTTP (port 11434)
  ┌───────▼──────┐
  │    Ollama    │
  │  (local LLM) │
  │  Llama3 /    │
  │  Mistral     │
  └──────────────┘
```

---

## Component Descriptions

### config.py
Central Pydantic settings object loaded from `.env`. All modules import settings from here — no hardcoded values anywhere.

### database/
- `models.py` — SQLAlchemy ORM: Conversation, Message, UserMemory, UserSettings
- `database.py` — Engine creation, session factory, `init_db()`, WAL mode
- `crud.py` — All database operations; no SQL outside this file

### ai_engine/
- `ollama_client.py` — HTTP client for Ollama. Checks server availability, lists models, sends chat requests. Never raises uncaught exceptions; always returns structured dicts.
- `model_manager.py` — Higher-level model selection with availability checks
- `prompt_manager.py` — Builds the `messages` list: system prompt + history + memory context + user message

### memory/
- `short_term.py` — In-memory list of current conversation messages. Sliding window of 50 messages. Reset on restart.
- `long_term.py` — Wraps database CRUD for persistent user memory. Refuses to store credential-like keys.

### tools/
- `base_tool.py` — Abstract base class all tools implement
- `calculator.py` — AST-based safe math evaluator (no `eval()`)
- `datetime_tool.py` — Returns current date/time
- `career_tool.py` — Structured career path and internship data
- `web_search.py` — Mock mode by default; wired for live API
- `memory_retrieval.py` — Searches long-term memory
- `registry.py` — Central registry with keyword-based auto-detection

### cia_integration/
- `cia_client.py` — HTTP client supporting mock and live modes. Mock data is realistic and clearly labelled.
- `cia_adapter.py` — Normalises raw CIA responses into clean dicts
- `career_guidance.py` — High-level service combining CIA data for the routes layer

### backend/
- `app.py` — FastAPI app with CORS, logging middleware, startup event (init_db + Ollama check)
- `api/routes/` — One file per resource: chat, models, memory, career, settings, tools
- `schemas/` — Pydantic request and response models with field validation

### frontend/
- `app.py` — Page config, CSS injection, sidebar routing
- `api_client.py` — All HTTP calls to the backend; connection errors return `{"success": False, ...}` never raise
- `components/` — sidebar, chat_ui, memory_panel, career_panel, settings_panel
- `styles.py` — Custom dark-theme CSS injected via `st.markdown`

---

## Request-Response Workflow (Chat)

```
User types message in Streamlit
        ↓
frontend/components/chat_ui.py → api_client.send_chat()
        ↓ POST /chat
backend/api/routes/chat.py
        ↓
  1. Resolve/create Conversation (DB)
  2. Load conversation history into ShortTermMemory
  3. ToolRegistry.auto_execute() — detect and run tool if applicable
  4. LongTermMemory.get_context_for_query() — fetch relevant memory
  5. PromptManager.build_messages() — assemble full message list
  6. OllamaClient.chat() — POST to Ollama /api/chat
  7. Persist user + assistant messages to DB
  8. Update ShortTermMemory
        ↓ ChatResponse JSON
frontend renders message in chat bubble
```

---

## Memory Workflow

**Short-term:**  
Messages added to `ShortTermMemory._messages` list → included in every subsequent Ollama call → cleared when user clicks "Clear Chat"

**Long-term:**  
User explicitly saves a memory via UI or API → stored in `user_memory` table → retrieved by `search_memories()` LIKE query → injected into system prompt as context block

---

## Tool Calling Workflow

```
User message arrives at chat route
        ↓
ToolRegistry.detect_tool(message) — regex keyword matching
        ↓ tool name or None
If tool detected:
  ToolRegistry.execute(tool_name, **args)
  Tool.execute() returns {"success": bool, "result": ..., "message": str}
        ↓
Tool result appended to user message as [Tool Result] block
        ↓
Full context (including tool result) sent to Ollama
Ollama incorporates tool result in its response
```

---

## CIA Integration Workflow

```
POST /career-guidance
        ↓
CareerGuidanceService.answer_career_question(question)
        ↓
CIAAdapter.career_recommendations() / skill_gap_analysis() / internship_listings()
        ↓
CIAClient — checks CIA_MODE env variable
  if mock: returns MOCK_* data (clearly labelled [DEMO])
  if live: HTTP call to CIA_API_BASE_URL with Bearer token
        ↓
CIAAdapter normalises response
        ↓
CareerResponse JSON returned to frontend
```

---

## Database Schema

```
conversations
  id, title, model_name, system_prompt, created_at, updated_at, is_active

messages
  id, conversation_id (FK), role, content, tool_calls (JSON), created_at

user_memory
  id, key, value, category, tags, created_at, updated_at

user_settings
  id, setting_key (UNIQUE), setting_value, description, updated_at
```
