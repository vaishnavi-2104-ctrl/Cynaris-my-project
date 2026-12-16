"""Tests for OllamaClient — all using mocks, no live Ollama required."""

import pytest
from unittest.mock import patch, MagicMock
from ai_engine.ollama_client import OllamaClient


class TestOllamaClientConnection:
    def test_is_running_true(self):
        client = OllamaClient()
        mock_response = MagicMock()
        mock_response.status_code = 200
        with patch.object(client._session, "get", return_value=mock_response):
            assert client.is_running() is True

    def test_is_running_false_connection_error(self):
        client = OllamaClient()
        from requests.exceptions import ConnectionError
        with patch.object(client._session, "get", side_effect=ConnectionError()):
            assert client.is_running() is False

    def test_is_running_false_timeout(self):
        client = OllamaClient()
        from requests.exceptions import Timeout
        with patch.object(client._session, "get", side_effect=Timeout()):
            assert client.is_running() is False

    def test_get_server_info_offline(self):
        client = OllamaClient()
        with patch.object(client, "is_running", return_value=False):
            info = client.get_server_info()
            assert info["status"] == "offline"
            assert info["models"] == []

    def test_get_server_info_online(self):
        with patch("ai_engine.ollama_client.OllamaClient.is_running", return_value=True), \
             patch("ai_engine.ollama_client.OllamaClient.list_models",
                   return_value=[{"name": "llama3"}]):
            client = OllamaClient()
            info = client.get_server_info()
            assert info["status"] == "online"
            assert any(m.get("name") == "llama3" for m in info["models"])


class TestOllamaClientModels:
    def test_list_models_success(self):
        client = OllamaClient()
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "models": [{"name": "llama3:latest"}, {"name": "mistral:latest"}]
        }
        with patch.object(client._session, "get", return_value=mock_resp):
            models = client.list_models()
            assert len(models) == 2
            assert models[0]["name"] == "llama3:latest"

    def test_list_model_names(self):
        client = OllamaClient()
        with patch.object(client, "list_models",
                          return_value=[{"name": "llama3:latest"}, {"name": "mistral:7b"}]):
            names = client.list_model_names()
            assert "llama3:latest" in names
            assert "mistral:7b" in names

    def test_model_is_available_exact_match(self):
        client = OllamaClient()
        with patch.object(client, "list_model_names", return_value=["llama3:latest", "mistral:7b"]):
            assert client.model_is_available("llama3:latest") is True
            assert client.model_is_available("llama3") is True
            assert client.model_is_available("gpt4") is False

    def test_model_is_available_prefix_match(self):
        client = OllamaClient()
        with patch.object(client, "list_model_names", return_value=["llama3:8b"]):
            assert client.model_is_available("llama3") is True


class TestOllamaClientChat:
    def test_chat_offline_returns_error(self):
        client = OllamaClient()
        with patch.object(client, "is_running", return_value=False):
            result = client.chat("llama3", [{"role": "user", "content": "hi"}])
            assert result["error"] is not None
            assert result["content"] is None

    def test_chat_success(self):
        client = OllamaClient()
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "message": {"content": "Hello, I am your AI assistant!"},
            "done": True,
            "eval_count": 15,
            "prompt_eval_count": 10,
        }
        with patch.object(client, "is_running", return_value=True), \
             patch.object(client, "resolve_model_name", return_value="llama3"), \
             patch.object(client._session, "post", return_value=mock_resp):
            result = client.chat("llama3", [{"role": "user", "content": "hi"}])
            assert result["error"] is None
            assert "Hello" in result["content"]
            assert result["done"] is True

    def test_chat_404_model_not_found(self):
        client = OllamaClient()
        from requests.exceptions import HTTPError
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        exc = HTTPError(response=mock_resp)
        with patch.object(client, "is_running", return_value=True), \
             patch.object(client, "resolve_model_name", return_value="unknownmodel"), \
             patch.object(client._session, "post", side_effect=exc):
            result = client.chat("unknownmodel", [])
            assert result["error"] is not None
            assert "not installed" in result["error"].lower()
