"""
Base class for all tools in the registry.
Every tool must inherit from BaseTool and implement execute().
"""

from abc import ABC, abstractmethod
from typing import Any


class BaseTool(ABC):
    name: str = ""
    description: str = ""
    parameters_schema: dict = {}

    @abstractmethod
    def execute(self, **kwargs) -> dict:
        """
        Execute the tool with given keyword arguments.
        Must return a dict with at least {"success": bool, "result": Any}.
        """

    def to_schema(self) -> dict:
        """Return OpenAI-compatible tool schema for Ollama structured calls."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters_schema,
            },
        }
