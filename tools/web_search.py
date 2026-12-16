"""
Web Search Tool.
In mock mode: returns a clearly labelled placeholder response.
In live mode: integrates with a configurable search API.
Never pretends to have searched when it hasn't.
"""

import logging
import requests
from .base_tool import BaseTool
from config import settings

logger = logging.getLogger(__name__)


class WebSearchTool(BaseTool):
    name = "web_search"
    description = (
        "Search the web for current information. "
        "Returns search results or a clear notice if search is unavailable."
    )
    parameters_schema = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search query string",
            }
        },
        "required": ["query"],
    }

    def execute(self, query: str, **kwargs) -> dict:
        if not query or not isinstance(query, str):
            return {"success": False, "result": None, "error": "Query must be a non-empty string"}

        query = query.strip()

        if settings.search_mode == "live" and settings.search_api_key:
            return self._live_search(query)
        else:
            return self._mock_response(query)

    def _mock_response(self, query: str) -> dict:
        """Return a clearly labelled mock response."""
        message = (
            f"**[MOCK MODE — No real search performed]**\n\n"
            f"Web search for: '{query}'\n\n"
            "To enable live web search, set SEARCH_MODE=live and "
            "SEARCH_API_KEY in your .env file.\n\n"
            "For now, I can answer this question using my training knowledge. "
            "Please ask me directly and I'll provide the best answer I can."
        )
        return {
            "success": True,
            "result": [],
            "message": message,
            "mode": "mock",
            "query": query,
        }

    def _live_search(self, query: str) -> dict:
        """Perform a real search via configured API."""
        try:
            # Generic search API integration pattern
            # Replace URL/params for your specific provider (DuckDuckGo, Brave, SerpAPI etc.)
            resp = requests.get(
                "https://api.search.example.com/search",
                params={"q": query, "key": settings.search_api_key, "num": 5},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            results = data.get("results", [])
            formatted = [
                {"title": r.get("title"), "url": r.get("url"), "snippet": r.get("snippet")}
                for r in results
            ]
            return {
                "success": True,
                "result": formatted,
                "message": f"Found {len(formatted)} results for '{query}'",
                "mode": "live",
                "query": query,
            }
        except Exception as exc:
            logger.warning("Live search failed: %s", exc)
            return {
                "success": False,
                "result": [],
                "error": f"Search failed: {exc}",
                "mode": "live",
                "query": query,
            }
