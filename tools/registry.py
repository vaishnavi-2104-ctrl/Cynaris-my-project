"""
Tool Registry — central registry for all available tools.
Handles tool lookup, execution, and keyword-based detection.
"""

import logging
import re
from typing import Optional
from .base_tool import BaseTool
from .calculator import CalculatorTool
from .datetime_tool import DateTimeTool
from .career_tool import CareerTool
from .web_search import WebSearchTool
from .memory_retrieval import MemoryRetrievalTool

logger = logging.getLogger(__name__)

# Keywords that suggest a specific tool should be used
TOOL_TRIGGERS = {
    "calculator": [
        r"\bcalculate\b", r"\bcompute\b", r"\bmath\b", r"\bsolve\b",
        r"\bwhat is \d", r"\d+\s*[\+\-\*\/\^]\s*\d+", r"\bsqrt\b",
        r"\bpercentage\b", r"\bpercent\b",
    ],
    "get_datetime": [
        r"\bwhat time\b", r"\bwhat date\b", r"\btoday\b", r"\bcurrent time\b",
        r"\bcurrent date\b", r"\bday of week\b", r"\bwhat day\b",
    ],
    "career_guidance": [
        r"\bcareer\b", r"\bjob\b", r"\binternship\b", r"\bresume\b",
        r"\bcv\b", r"\bskills?\b.*\blearn\b", r"\broadmap\b",
        r"\bhow to become\b", r"\bget a job\b", r"\bjob search\b",
    ],
    "web_search": [
        r"\bsearch\b.*\bweb\b", r"\bsearch\b.*\bonline\b",
        r"\blook up\b", r"\bfind online\b", r"\blatest news\b",
    ],
    "retrieve_memory": [
        r"\bremember\b", r"\bdo you know my\b", r"\bwhat did i (say|tell)\b",
        r"\bmy (preference|project|goal|skill)\b", r"\brecall\b",
    ],
}


class ToolRegistry:
    """Central registry managing tool lifecycle and dispatch."""

    def __init__(self):
        self._tools: dict[str, BaseTool] = {}
        self._register_defaults()

    def _register_defaults(self):
        for tool in [
            CalculatorTool(),
            DateTimeTool(),
            CareerTool(),
            WebSearchTool(),
            MemoryRetrievalTool(),
        ]:
            self.register(tool)

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool
        logger.debug("Registered tool: %s", tool.name)

    def get(self, name: str) -> Optional[BaseTool]:
        return self._tools.get(name)

    def all_tools(self) -> list[dict]:
        return [
            {"name": t.name, "description": t.description}
            for t in self._tools.values()
        ]

    def all_schemas(self) -> list[dict]:
        return [t.to_schema() for t in self._tools.values()]

    def execute(self, tool_name: str, **kwargs) -> dict:
        """Execute a named tool with given parameters."""
        tool = self.get(tool_name)
        if not tool:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found. Available: {list(self._tools.keys())}",
            }
        try:
            logger.info("Executing tool: %s with args: %s", tool_name, kwargs)
            result = tool.execute(**kwargs)
            return result
        except Exception as exc:
            logger.error("Tool '%s' raised exception: %s", tool_name, exc)
            return {"success": False, "error": f"Tool execution error: {exc}"}

    def detect_tool(self, user_message: str) -> Optional[str]:
        """
        Detect which tool (if any) is relevant to the user message.
        Returns the tool name or None.
        Uses regex keyword matching as a fallback for models without native tool calls.
        """
        lower = user_message.lower()
        for tool_name, patterns in TOOL_TRIGGERS.items():
            for pattern in patterns:
                if re.search(pattern, lower):
                    return tool_name
        return None

    def auto_execute(self, user_message: str) -> Optional[dict]:
        """
        Automatically detect and execute a tool based on the user message.
        Returns tool result dict or None if no tool triggered.
        """
        tool_name = self.detect_tool(user_message)
        if not tool_name:
            return None

        logger.info("Auto-detected tool: %s", tool_name)

        # Build minimal args from message
        if tool_name == "calculator":
            # Try to extract expression from message
            match = re.search(r"[\d\s\+\-\*\/\^\(\)\.sqrtlogsincostan]+", user_message)
            expr = match.group(0).strip() if match else user_message
            return self.execute(tool_name, expression=expr)
        elif tool_name == "get_datetime":
            return self.execute(tool_name, format="full")
        elif tool_name == "career_guidance":
            # Detect role
            role = "ai_ml_engineer"
            if "python" in user_message.lower():
                role = "python_developer"
            elif "data scien" in user_message.lower():
                role = "data_scientist"
            elif "devops" in user_message.lower():
                role = "devops_engineer"
            query_type = "career_path"
            if "resume" in user_message.lower() or "cv" in user_message.lower():
                query_type = "resume_tips"
            elif "internship" in user_message.lower():
                query_type = "internship_tips"
            elif "skill" in user_message.lower():
                query_type = "skills"
            return self.execute(tool_name, query_type=query_type, career_role=role)
        elif tool_name == "web_search":
            return self.execute(tool_name, query=user_message)
        elif tool_name == "retrieve_memory":
            return self.execute(tool_name, query=user_message)
        else:
            return self.execute(tool_name)
