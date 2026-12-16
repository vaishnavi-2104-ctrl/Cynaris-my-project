"""
Prompt manager: builds the message list sent to Ollama.
Combines system prompt, conversation history, and user message.
"""

from typing import Optional
from database.crud import get_setting, get_all_memories
from database.database import SessionLocal

DEFAULT_SYSTEM_PROMPT = """You are a helpful, intelligent, professional local AI assistant.

Your responsibilities:
- Answer technical questions clearly and accurately
- Explain programming concepts with examples
- Help with Python development and debugging
- Support AI and ML learning
- Assist with project development
- Provide career guidance and learning roadmaps
- Help with problem-solving

Guidelines:
- Give clear, structured answers with headings when helpful
- Explain complex concepts in simple terms
- Remember and use relevant context from the conversation
- Never invent facts — say "I don't know" if uncertain
- Clearly communicate any errors or limitations
- Use available tools when they would help the user"""


class PromptManager:
    def __init__(self):
        pass

    def get_system_prompt(self, override: Optional[str] = None) -> str:
        """Return the system prompt: override > DB setting > default."""
        if override:
            return override
        db = SessionLocal()
        try:
            stored = get_setting(db, "system_prompt")
            return stored if stored else DEFAULT_SYSTEM_PROMPT
        finally:
            db.close()

    def build_messages(
        self,
        user_message: str,
        conversation_history: list[dict],
        system_prompt: Optional[str] = None,
        memory_context: Optional[str] = None,
        max_history: int = 20,
    ) -> list[dict]:
        """
        Build the full messages list for Ollama.

        Returns a list of {"role": ..., "content": ...} dicts.
        """
        sys_prompt = self.get_system_prompt(system_prompt)

        # Optionally inject memory context into system prompt
        if memory_context:
            sys_prompt += f"\n\n--- Relevant User Memory ---\n{memory_context}"

        messages = [{"role": "system", "content": sys_prompt}]

        # Trim history to last N messages
        recent = conversation_history[-max_history:] if len(conversation_history) > max_history else conversation_history
        for msg in recent:
            if msg.get("role") in ("user", "assistant"):
                messages.append({"role": msg["role"], "content": msg["content"]})

        # Append the new user message
        messages.append({"role": "user", "content": user_message})
        return messages

    def build_career_prompt(self, user_question: str) -> str:
        """Augment a career-related question with structured context."""
        return (
            f"The user is asking a career-related question. "
            f"Provide specific, actionable advice with concrete steps, skill recommendations, "
            f"and resource suggestions.\n\nQuestion: {user_question}"
        )

    def extract_memory_context(self, query: str) -> str:
        """Retrieve relevant long-term memory and format it as context."""
        db = SessionLocal()
        try:
            from database.crud import search_memories
            memories = search_memories(db, query)
            if not memories:
                return ""
            lines = [f"- {m.key}: {m.value}" for m in memories[:5]]
            return "\n".join(lines)
        finally:
            db.close()
