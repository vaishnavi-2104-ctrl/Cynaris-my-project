"""
Frontend API client — wraps all calls to the FastAPI backend.
Handles connection errors gracefully so the UI never crashes on backend failure.
"""

import logging
import requests
from requests.exceptions import ConnectionError, Timeout, RequestException

logger = logging.getLogger(__name__)

BACKEND_URL = "http://127.0.0.1:8000"
TIMEOUT = 120


def _get(endpoint: str, params: dict = None) -> dict:
    try:
        resp = requests.get(f"{BACKEND_URL}{endpoint}", params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except (ConnectionError, Timeout):
        return {"success": False, "error": "Cannot connect to backend. Is it running?"}
    except requests.exceptions.HTTPError as exc:
        try:
            return {"success": False, "error": exc.response.json().get("detail", str(exc))}
        except Exception:
            return {"success": False, "error": str(exc)}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


def _post(endpoint: str, payload: dict) -> dict:
    try:
        resp = requests.post(f"{BACKEND_URL}{endpoint}", json=payload, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except (ConnectionError, Timeout):
        return {"success": False, "error": "Cannot connect to backend. Is it running?"}
    except requests.exceptions.HTTPError as exc:
        try:
            detail = exc.response.json()
            return {"success": False, "error": str(detail)}
        except Exception:
            return {"success": False, "error": str(exc)}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


def _delete(endpoint: str) -> dict:
    try:
        resp = requests.delete(f"{BACKEND_URL}{endpoint}", timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:
        return {"success": False, "error": str(exc)}


# ------------------------------------------------------------------ #
#  Health
# ------------------------------------------------------------------ #
def get_health() -> dict:
    return _get("/health")


# ------------------------------------------------------------------ #
#  Models
# ------------------------------------------------------------------ #
def get_models() -> dict:
    return _get("/models")


# ------------------------------------------------------------------ #
#  Chat
# ------------------------------------------------------------------ #
def send_chat(message: str, model: str, conversation_id: int = None,
              system_prompt: str = None, temperature: float = 0.7,
              use_tools: bool = True, use_memory: bool = True) -> dict:
    payload = {
        "message": message,
        "model": model,
        "conversation_id": conversation_id,
        "system_prompt": system_prompt,
        "temperature": temperature,
        "use_tools": use_tools,
        "use_memory": use_memory,
    }
    return _post("/chat", payload)


# ------------------------------------------------------------------ #
#  History
# ------------------------------------------------------------------ #
def get_history() -> dict:
    return _get("/history")


def clear_history() -> dict:
    return _delete("/history")


def get_conversation_messages(conv_id: int) -> dict:
    return _get(f"/history/{conv_id}/messages")


# ------------------------------------------------------------------ #
#  Memory
# ------------------------------------------------------------------ #
def get_memories(category: str = None) -> dict:
    params = {"category": category} if category else None
    return _get("/memory", params=params)


def save_memory(key: str, value: str, category: str = "general", tags: str = None) -> dict:
    return _post("/memory", {"key": key, "value": value, "category": category, "tags": tags})


def delete_memory(memory_id: int) -> dict:
    return _delete(f"/memory/{memory_id}")


def clear_all_memories() -> dict:
    return _delete("/memory")


# ------------------------------------------------------------------ #
#  Career Guidance
# ------------------------------------------------------------------ #
def get_career_guidance(question: str, current_skills: list = None,
                        target_role: str = None, resume_text: str = None) -> dict:
    return _post("/career-guidance", {
        "question": question,
        "current_skills": current_skills,
        "target_role": target_role,
        "resume_text": resume_text,
    })


def get_career_paths() -> dict:
    return _get("/career-guidance/paths")


def get_internships(role: str = None) -> dict:
    params = {"role": role} if role else None
    return _get("/career-guidance/internships", params=params)


def get_cia_status() -> dict:
    return _get("/career-guidance/status")


# ------------------------------------------------------------------ #
#  Tools
# ------------------------------------------------------------------ #
def get_tools() -> dict:
    return _get("/tools")


# ------------------------------------------------------------------ #
#  Settings
# ------------------------------------------------------------------ #
def get_settings() -> dict:
    return _get("/settings")


def update_setting(key: str, value: str) -> dict:
    return _post("/settings", {"setting_key": key, "setting_value": value})
