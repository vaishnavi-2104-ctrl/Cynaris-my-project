"""
Ollama HTTP client.
Handles connection checking, model listing, and chat completions.
Never raises uncaught exceptions to callers — always returns structured results.
"""

import logging
import json
from typing import Optional, Generator
import requests
from requests.exceptions import ConnectionError, Timeout, RequestException

from config import settings

logger = logging.getLogger(__name__)


class OllamaConnectionError(Exception):
    """Raised when Ollama server is unreachable."""


class OllamaModelNotFound(Exception):
    """Raised when the requested model is not installed."""


class OllamaClient:
    """Client for the local Ollama REST API."""

    def __init__(self, base_url: Optional[str] = None, timeout: Optional[int] = None):
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.timeout = timeout or settings.ollama_timeout
        self._session = requests.Session()
        self._session.headers.update({"Content-Type": "application/json"})

    # ------------------------------------------------------------------ #
    #  Connection & Health
    # ------------------------------------------------------------------ #

    def is_running(self) -> bool:
        """Return True if the Ollama server is reachable."""
        try:
            resp = self._session.get(f"{self.base_url}/api/tags", timeout=5)
            return resp.status_code == 200
        except (ConnectionError, Timeout, RequestException):
            return False

    def get_server_info(self) -> dict:
        """Return basic server health information."""
        if not self.is_running():
            return {"status": "offline", "url": self.base_url, "models": []}
        try:
            models = self.list_models()
            return {"status": "online", "url": self.base_url, "models": models}
        except Exception as exc:
            return {"status": "error", "url": self.base_url, "error": str(exc), "models": []}

    # ------------------------------------------------------------------ #
    #  Model Management
    # ------------------------------------------------------------------ #

    def list_models(self) -> list[dict]:
        """Return list of installed models from Ollama."""
        try:
            resp = self._session.get(f"{self.base_url}/api/tags", timeout=10)
            resp.raise_for_status()
            data = resp.json()
            return data.get("models", [])
        except (ConnectionError, Timeout):
            raise OllamaConnectionError(
                f"Cannot reach Ollama at {self.base_url}. "
                "Ensure Ollama is installed and running: https://ollama.ai"
            )
        except RequestException as exc:
            raise OllamaConnectionError(f"Ollama request failed: {exc}")

    def list_model_names(self) -> list[str]:
        """Return just the model name strings."""
        models = self.list_models()
        return [m.get("name", "") for m in models if m.get("name")]

    def model_is_available(self, model_name: str) -> bool:
        """Return True if the named model is installed locally."""
        try:
            names = self.list_model_names()
            # Support both exact match and prefix match (e.g., "llama3" matches "llama3:latest")
            for name in names:
                if name == model_name or name.startswith(model_name + ":"):
                    return True
            return False
        except OllamaConnectionError:
            return False

    def resolve_model_name(self, model_name: str) -> str:
        """Resolve an ambiguous model name to the installed version."""
        try:
            names = self.list_model_names()
            if model_name in names:
                return model_name
            for name in names:
                if name.startswith(model_name + ":"):
                    return name
        except OllamaConnectionError:
            pass
        return model_name

    # ------------------------------------------------------------------ #
    #  Chat / Generate
    # ------------------------------------------------------------------ #

    def chat(self, model: str, messages: list[dict],
             temperature: float = 0.7,
             stream: bool = False) -> dict:
        """
        Send a chat request to Ollama.

        Args:
            model: Model name (e.g. "llama3")
            messages: List of {"role": ..., "content": ...} dicts
            temperature: Sampling temperature
            stream: If True, returns a streaming generator instead

        Returns:
            dict with keys: content, model, done, error (if any)
        """
        if not self.is_running():
            return {
                "content": None,
                "error": (
                    "Ollama is not running. Please start it with: ollama serve\n"
                    "Install from: https://ollama.ai"
                ),
                "model": model,
                "done": False,
            }

        resolved = self.resolve_model_name(model)

        payload = {
            "model": resolved,
            "messages": messages,
            "stream": stream,
            "options": {"temperature": temperature},
        }

        try:
            resp = self._session.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
                stream=stream,
            )
            resp.raise_for_status()

            if stream:
                return self._handle_stream(resp, resolved)

            data = resp.json()
            content = data.get("message", {}).get("content", "")
            return {
                "content": content,
                "model": resolved,
                "done": data.get("done", True),
                "error": None,
                "usage": {
                    "prompt_tokens": data.get("prompt_eval_count", 0),
                    "completion_tokens": data.get("eval_count", 0),
                },
            }

        except (ConnectionError, Timeout):
            return {
                "content": None,
                "error": f"Connection to Ollama timed out after {self.timeout}s. "
                         "Try a smaller model or increase OLLAMA_TIMEOUT in .env",
                "model": resolved,
                "done": False,
            }
        except requests.exceptions.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404:
                return {
                    "content": None,
                    "error": (
                        f"Model '{model}' is not installed. "
                        f"Install it with: ollama pull {model}"
                    ),
                    "model": model,
                    "done": False,
                }
            return {
                "content": None,
                "error": f"Ollama HTTP error: {exc}",
                "model": model,
                "done": False,
            }
        except RequestException as exc:
            return {
                "content": None,
                "error": f"Ollama request error: {exc}",
                "model": model,
                "done": False,
            }

    def _handle_stream(self, response, model: str) -> dict:
        """Accumulate a streamed response into a single dict."""
        full_content = []
        try:
            for line in response.iter_lines():
                if line:
                    chunk = json.loads(line)
                    part = chunk.get("message", {}).get("content", "")
                    full_content.append(part)
                    if chunk.get("done"):
                        break
        except Exception as exc:
            logger.warning("Stream error: %s", exc)

        return {
            "content": "".join(full_content),
            "model": model,
            "done": True,
            "error": None,
        }

    def pull_model(self, model_name: str) -> dict:
        """Trigger a model pull (non-blocking, returns immediately with status)."""
        if not self.is_running():
            return {"success": False, "error": "Ollama is not running"}
        try:
            resp = self._session.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name, "stream": False},
                timeout=300,
            )
            resp.raise_for_status()
            return {"success": True, "model": model_name, "message": f"Model '{model_name}' pulled successfully"}
        except Exception as exc:
            return {"success": False, "error": str(exc)}
