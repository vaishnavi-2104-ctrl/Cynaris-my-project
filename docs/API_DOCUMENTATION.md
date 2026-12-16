# API Documentation

Base URL: `http://localhost:8000`  
Interactive Swagger UI: `http://localhost:8000/docs`

All responses are JSON. Successful responses include `"success": true`. Errors include `"success": false` and an `"error"` string.

---

## Health

### GET /health
Returns application and Ollama status.

**Response:**
```json
{
  "success": true,
  "status": "healthy",
  "ollama_status": "online",
  "ollama_url": "http://localhost:11434",
  "version": "1.0.0",
  "models_available": ["llama3:latest", "mistral:latest"]
}
```

### GET /
Returns basic app info and links.

---

## Models

### GET /models
List all installed Ollama models.

**Response:**
```json
{
  "success": true,
  "models": [{"name": "llama3:latest"}, {"name": "mistral:latest"}],
  "current_model": "llama3",
  "ollama_online": true
}
```

### POST /models/select?model_name={name}
Set the active model.

### GET /models/status
Full model manager status including preferred models list.

### POST /models/pull?model_name={name}
Trigger an Ollama model pull (requires Ollama running).

---

## Chat

### POST /chat
Send a message and get an AI response.

**Request body:**
```json
{
  "message": "What is Python?",
  "model": "llama3",
  "conversation_id": null,
  "system_prompt": null,
  "temperature": 0.7,
  "use_tools": true,
  "use_memory": true
}
```

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| message | string | yes | — | User message (1–10000 chars) |
| model | string | no | llama3 | Ollama model name |
| conversation_id | int | no | null | Existing conversation (omit to create new) |
| system_prompt | string | no | null | Override system prompt |
| temperature | float | no | 0.7 | 0.0–2.0 |
| use_tools | bool | no | true | Enable auto tool detection |
| use_memory | bool | no | true | Inject long-term memory context |

**Response:**
```json
{
  "success": true,
  "message": "Python is a high-level programming language...",
  "model": "llama3:latest",
  "conversation_id": 1,
  "tool_used": null,
  "tool_result": null,
  "error": null
}
```

**Error response (Ollama offline):**
```json
{
  "success": false,
  "message": "Ollama is not running. Please start it with: ollama serve",
  "model": "llama3",
  "conversation_id": 1,
  "error": "Ollama is not running..."
}
```

### GET /history
List all active conversations.

**Response:**
```json
{
  "success": true,
  "conversations": [
    {
      "id": 1,
      "title": "What is Python?",
      "model_name": "llama3",
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T10:35:00",
      "message_count": 4
    }
  ],
  "count": 1
}
```

### DELETE /history
Clear all conversations (soft delete).

**Response:** `{"success": true, "cleared": 3, "message": "Cleared 3 conversations"}`

### GET /history/{conversation_id}/messages
Get all messages for a specific conversation.

---

## Memory

### GET /memory
Retrieve all saved memory entries.

**Query params:** `category` (optional) — filter by: `general`, `preference`, `project`, `skill`, `career`

**Response:**
```json
{
  "success": true,
  "memories": [
    {
      "id": 1,
      "key": "preferred_language",
      "value": "Python",
      "category": "preference",
      "tags": "programming",
      "updated_at": "2024-01-15T10:00:00"
    }
  ],
  "count": 1
}
```

### POST /memory
Save a memory entry.

**Request body:**
```json
{
  "key": "preferred_language",
  "value": "Python",
  "category": "preference",
  "tags": "programming,language"
}
```

| Field | Required | Validation |
|---|---|---|
| key | yes | 1–255 chars |
| value | yes | 1–5000 chars |
| category | no | one of: general, preference, project, skill, career |
| tags | no | comma-separated, max 500 chars |

**Response:** `{"success": true, "id": 1, "key": "preferred_language", "message": "Memory saved"}`

### DELETE /memory/{memory_id}
Delete a specific memory entry. Returns 404 if not found.

### DELETE /memory
Clear all memory entries.

### GET /memory/search?q={query}
Full-text search across key, value, and tags.

---

## Career Guidance

### POST /career-guidance
Get career guidance using the CIA integration.

**Request body:**
```json
{
  "question": "How do I become an AI engineer?",
  "current_skills": ["Python", "SQL"],
  "target_role": "AI/ML Engineer",
  "resume_text": null
}
```

If `resume_text` is provided, returns resume analysis instead of career path guidance.

**Response:**
```json
{
  "success": true,
  "mode": "mock",
  "answer": "**Career Path Recommendations [DEMO]**\n...",
  "data": { ... },
  "error": null
}
```

### GET /career-guidance/status
CIA integration status (mock/live/offline).

### GET /career-guidance/paths?entry_level=true
Structured career path list.

### GET /career-guidance/internships?role=ML
Internship listings, optionally filtered by role.

---

## Tools

### GET /tools
List all registered tools with descriptions.

**Response:**
```json
{
  "success": true,
  "tools": [
    {"name": "calculator", "description": "Perform safe mathematical calculations..."},
    {"name": "get_datetime", "description": "Get the current date and time..."},
    {"name": "career_guidance", "description": "Career path recommendations..."},
    {"name": "web_search", "description": "Search the web..."},
    {"name": "retrieve_memory", "description": "Search long-term memory..."}
  ]
}
```

### POST /tools/execute?tool_name={name}
Execute a tool directly with optional params body.

---

## Settings

### GET /settings
Get all application settings as a key-value dict.

### POST /settings
Update a setting.

**Request body:**
```json
{
  "setting_key": "system_prompt",
  "setting_value": "You are a helpful AI assistant.",
  "description": "Default system prompt"
}
```

### GET /settings/{key}
Get a single setting value.

---

## HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 422 | Validation error (check request body) |
| 404 | Resource not found |
| 500 | Internal server error |

---

## Error Format

All errors follow this structure:
```json
{
  "success": false,
  "error": "Human-readable error message",
  "detail": "Optional technical detail"
}
```
