"""
Model manager: wraps OllamaClient with higher-level model selection logic.
"""

import logging
from typing import Optional
from .ollama_client import OllamaClient
from config import settings

logger = logging.getLogger(__name__)

PREFERRED_MODELS = ["llama3", "mistral", "llama3:8b", "llama3:70b", "mistral:7b"]


class ModelManager:
    def __init__(self, client: Optional[OllamaClient] = None):
        self.client = client or OllamaClient()
        self._current_model: str = settings.ollama_default_model

    @property
    def current_model(self) -> str:
        return self._current_model

    def set_model(self, model_name: str) -> dict:
        """Set the active model. Returns status dict."""
        available = self.get_available_models()
        # Allow setting even if Ollama is offline (will error at chat time)
        self._current_model = model_name
        is_installed = any(
            m == model_name or m.startswith(model_name + ":")
            for m in available
        )
        if not is_installed:
            return {
                "success": True,
                "model": model_name,
                "warning": f"Model '{model_name}' may not be installed. Run: ollama pull {model_name}",
            }
        return {"success": True, "model": model_name}

    def get_available_models(self) -> list[str]:
        """Return list of installed model names."""
        try:
            return self.client.list_model_names()
        except Exception:
            return []

    def get_model_status(self) -> dict:
        """Return full model status for the UI."""
        server_info = self.client.get_server_info()
        installed = self.get_available_models()
        preferred_available = [m for m in PREFERRED_MODELS if any(
            i == m or i.startswith(m + ":") for i in installed
        )]
        return {
            "server_status": server_info["status"],
            "current_model": self._current_model,
            "installed_models": installed,
            "preferred_models": PREFERRED_MODELS,
            "preferred_available": preferred_available,
            "ollama_url": settings.ollama_base_url,
        }

    def validate_model(self, model_name: str) -> tuple[bool, str]:
        """Return (is_valid, message)."""
        if not self.client.is_running():
            return False, "Ollama server is not running. Start it with: ollama serve"
        if not self.client.model_is_available(model_name):
            return False, f"Model '{model_name}' is not installed. Run: ollama pull {model_name}"
        return True, f"Model '{model_name}' is ready"
