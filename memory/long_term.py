"""
Long-term persistent memory backed by SQLite.
Provides save/retrieve/search/delete operations.
Data survives application restarts.
"""

import logging
from typing import Optional
from sqlalchemy.orm import Session

from database.crud import (
    save_memory, get_all_memories, get_memory,
    search_memories, delete_memory, clear_all_memories
)
from database.database import SessionLocal

logger = logging.getLogger(__name__)

# Categories for organised memory storage
CATEGORIES = {
    "preference": "User preferences and settings",
    "project": "Project-related information",
    "skill": "Skills and learning goals",
    "career": "Career goals and plans",
    "general": "General notes",
}


class LongTermMemory:
    """
    Wrapper around database CRUD for user long-term memory.
    Intentionally does NOT store passwords, API keys, or credentials.
    """

    # ------------------------------------------------------------------ #
    #  Write
    # ------------------------------------------------------------------ #

    def save(self, key: str, value: str,
             category: str = "general",
             tags: Optional[str] = None,
             db: Optional[Session] = None) -> dict:
        """Save or update a memory entry."""
        # Safety: refuse credential-like keys
        forbidden = ["password", "api_key", "secret", "token", "credential"]
        if any(f in key.lower() for f in forbidden):
            return {"success": False, "error": "Storing credentials in memory is not allowed."}

        _db = db or SessionLocal()
        try:
            mem = save_memory(_db, key=key, value=value, category=category, tags=tags)
            return {
                "success": True,
                "id": mem.id,
                "key": mem.key,
                "category": mem.category,
            }
        except Exception as exc:
            logger.error("Failed to save memory: %s", exc)
            return {"success": False, "error": str(exc)}
        finally:
            if db is None:
                _db.close()

    # ------------------------------------------------------------------ #
    #  Read
    # ------------------------------------------------------------------ #

    def get_all(self, category: Optional[str] = None,
                db: Optional[Session] = None) -> list[dict]:
        """Return all memory entries, optionally filtered by category."""
        _db = db or SessionLocal()
        try:
            memories = get_all_memories(_db, category=category)
            return [
                {
                    "id": m.id,
                    "key": m.key,
                    "value": m.value,
                    "category": m.category,
                    "tags": m.tags,
                    "updated_at": m.updated_at.isoformat(),
                }
                for m in memories
            ]
        finally:
            if db is None:
                _db.close()

    def search(self, query: str, db: Optional[Session] = None) -> list[dict]:
        """Search memories by key, value, or tags."""
        _db = db or SessionLocal()
        try:
            memories = search_memories(_db, query)
            return [
                {
                    "id": m.id,
                    "key": m.key,
                    "value": m.value,
                    "category": m.category,
                    "tags": m.tags,
                }
                for m in memories
            ]
        finally:
            if db is None:
                _db.close()

    def get_context_for_query(self, query: str) -> str:
        """Return formatted memory context relevant to a query."""
        results = self.search(query)
        if not results:
            return ""
        lines = [f"- {r['key']}: {r['value']}" for r in results[:5]]
        return "Relevant user information:\n" + "\n".join(lines)

    # ------------------------------------------------------------------ #
    #  Delete
    # ------------------------------------------------------------------ #

    def delete(self, memory_id: int, db: Optional[Session] = None) -> dict:
        """Delete a single memory entry by ID."""
        _db = db or SessionLocal()
        try:
            success = delete_memory(_db, memory_id)
            return {"success": success, "id": memory_id}
        finally:
            if db is None:
                _db.close()

    def clear_all(self, db: Optional[Session] = None) -> dict:
        """Delete all memory entries."""
        _db = db or SessionLocal()
        try:
            count = clear_all_memories(_db)
            return {"success": True, "deleted": count}
        finally:
            if db is None:
                _db.close()

    @staticmethod
    def available_categories() -> dict:
        return CATEGORIES
