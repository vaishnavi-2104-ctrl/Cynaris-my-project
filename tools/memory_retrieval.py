"""
Memory Retrieval Tool — searches long-term memory for relevant user information.
"""

from .base_tool import BaseTool
from memory.long_term import LongTermMemory


class MemoryRetrievalTool(BaseTool):
    name = "retrieve_memory"
    description = (
        "Search and retrieve relevant information from the user's long-term memory. "
        "Use this to recall saved preferences, project details, skills, and career goals."
    )
    parameters_schema = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search term to find relevant memories",
            },
            "category": {
                "type": "string",
                "description": "Optional category filter: 'preference', 'project', 'skill', 'career', 'general'",
                "enum": ["preference", "project", "skill", "career", "general"],
            },
        },
        "required": ["query"],
    }

    def __init__(self):
        self._ltm = LongTermMemory()

    def execute(self, query: str, category: str = None, **kwargs) -> dict:
        if not query:
            return {"success": False, "result": None, "error": "Query is required"}

        results = self._ltm.search(query)

        if category:
            results = [r for r in results if r.get("category") == category]

        if not results:
            return {
                "success": True,
                "result": [],
                "message": f"No saved memories found for '{query}'.",
            }

        formatted = "\n".join(
            f"• [{r['category']}] {r['key']}: {r['value']}"
            for r in results[:10]
        )
        return {
            "success": True,
            "result": results,
            "message": f"Found {len(results)} memory entries:\n{formatted}",
        }
