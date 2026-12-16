"""
Short-term (in-process) conversation memory.
Stores the current conversation's message history in memory only.
Resets on application restart — use LongTermMemory for persistence.
"""

from datetime import datetime
from typing import Optional


class ShortTermMemory:
    """
    Stores the current conversation context in a simple list.
    Thread-local; one instance per active conversation session.
    """

    def __init__(self, max_messages: int = 50):
        self.max_messages = max_messages
        self._messages: list[dict] = []
        self._conversation_id: Optional[int] = None
        self._model: str = "llama3"
        self._created_at: datetime = datetime.utcnow()

    # ------------------------------------------------------------------ #
    #  Properties
    # ------------------------------------------------------------------ #

    @property
    def messages(self) -> list[dict]:
        return list(self._messages)

    @property
    def conversation_id(self) -> Optional[int]:
        return self._conversation_id

    @property
    def message_count(self) -> int:
        return len(self._messages)

    # ------------------------------------------------------------------ #
    #  Operations
    # ------------------------------------------------------------------ #

    def set_conversation(self, conversation_id: int, model: str = "llama3") -> None:
        """Bind this memory to a conversation ID."""
        self._conversation_id = conversation_id
        self._model = model

    def add_message(self, role: str, content: str,
                    tool_calls: Optional[dict] = None) -> dict:
        """Add a message and enforce max_messages limit (sliding window)."""
        msg = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        }
        if tool_calls:
            msg["tool_calls"] = tool_calls
        self._messages.append(msg)
        # Keep only the most recent messages
        if len(self._messages) > self.max_messages:
            self._messages = self._messages[-self.max_messages:]
        return msg

    def get_recent(self, n: int = 10) -> list[dict]:
        """Return the last n messages."""
        return self._messages[-n:]

    def get_for_llm(self, max_messages: int = 20) -> list[dict]:
        """Return messages formatted for Ollama (role + content only)."""
        recent = self._messages[-max_messages:]
        return [{"role": m["role"], "content": m["content"]} for m in recent]

    def clear(self) -> None:
        """Clear all messages from short-term memory."""
        self._messages.clear()

    def load_from_db(self, messages: list) -> None:
        """Pre-populate from database Message ORM objects."""
        self._messages = []
        for msg in messages:
            self._messages.append({
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.created_at.isoformat() if msg.created_at else "",
            })

    def to_summary(self) -> str:
        """Return a brief text summary of the conversation so far."""
        if not self._messages:
            return "No conversation history."
        lines = []
        for msg in self._messages[-6:]:
            prefix = "User" if msg["role"] == "user" else "Assistant"
            snippet = msg["content"][:100] + ("..." if len(msg["content"]) > 100 else "")
            lines.append(f"{prefix}: {snippet}")
        return "\n".join(lines)
