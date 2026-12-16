"""
Integration tests for FastAPI endpoints.
Uses TestClient with in-memory DB and mocked Ollama.
"""

import pytest
from unittest.mock import patch


class TestHealthEndpoint:
    def test_health_check(self, test_client, mock_ollama_offline):
        resp = test_client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert "ollama_status" in data

    def test_root(self, test_client):
        resp = test_client.get("/")
        assert resp.status_code == 200
        data = resp.json()
        assert "app" in data
        assert "docs" in data


class TestModelsEndpoints:
    def test_list_models_offline(self, test_client, mock_ollama_offline):
        resp = test_client.get("/models")
        assert resp.status_code == 200
        data = resp.json()
        assert "models" in data
        assert "ollama_online" in data
        assert data["ollama_online"] is False

    def test_list_models_online(self, test_client):
        from unittest.mock import patch
        mock_status = {
            "server_status": "online",
            "current_model": "llama3",
            "installed_models": ["llama3:latest", "mistral:latest"],
            "preferred_models": ["llama3", "mistral"],
            "preferred_available": ["llama3", "mistral"],
            "ollama_url": "http://localhost:11434",
        }
        with patch("backend.api.routes.models._manager.get_model_status", return_value=mock_status):
            resp = test_client.get("/models")
            assert resp.status_code == 200
            data = resp.json()
            assert data["ollama_online"] is True


class TestChatEndpoints:
    def test_chat_creates_conversation(self, test_client, mock_ollama_online):
        resp = test_client.post("/chat", json={
            "message": "Hello, how are you?",
            "model": "llama3",
            "use_tools": False,
            "use_memory": False,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["conversation_id"] is not None
        assert "mocked" in data["message"].lower() or len(data["message"]) > 0

    def test_chat_ollama_offline(self, test_client, mock_ollama_offline):
        with patch("backend.api.routes.chat._ollama.chat", return_value={
            "content": None,
            "error": "Ollama is not running.",
            "model": "llama3",
            "done": False,
        }):
            resp = test_client.post("/chat", json={
                "message": "Test message",
                "model": "llama3",
                "use_tools": False,
                "use_memory": False,
            })
            assert resp.status_code == 200
            data = resp.json()
            assert data["success"] is False
            assert data["error"] is not None

    def test_chat_reuses_conversation(self, test_client, mock_ollama_online):
        # First message
        resp1 = test_client.post("/chat", json={
            "message": "First message",
            "model": "llama3",
            "use_tools": False,
            "use_memory": False,
        })
        conv_id = resp1.json()["conversation_id"]

        # Second message in same conversation
        resp2 = test_client.post("/chat", json={
            "message": "Second message",
            "model": "llama3",
            "conversation_id": conv_id,
            "use_tools": False,
            "use_memory": False,
        })
        assert resp2.status_code == 200
        assert resp2.json()["conversation_id"] == conv_id

    def test_chat_invalid_message(self, test_client):
        resp = test_client.post("/chat", json={"message": "", "model": "llama3"})
        assert resp.status_code == 422

    def test_get_history(self, test_client, mock_ollama_online):
        # Create a conversation first
        test_client.post("/chat", json={
            "message": "History test",
            "model": "llama3",
            "use_tools": False,
            "use_memory": False,
        })
        resp = test_client.get("/history")
        assert resp.status_code == 200
        data = resp.json()
        assert "conversations" in data
        assert data["count"] >= 1

    def test_clear_history(self, test_client, mock_ollama_online):
        test_client.post("/chat", json={
            "message": "To be cleared",
            "model": "llama3",
            "use_tools": False,
            "use_memory": False,
        })
        resp = test_client.delete("/history")
        assert resp.status_code == 200
        assert resp.json()["success"] is True


class TestMemoryEndpoints:
    def test_save_memory(self, test_client):
        resp = test_client.post("/memory", json={
            "key": "test_key",
            "value": "test_value",
            "category": "general",
        })
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_get_memories(self, test_client):
        test_client.post("/memory", json={"key": "k1", "value": "v1", "category": "general"})
        resp = test_client.get("/memory")
        assert resp.status_code == 200
        data = resp.json()
        assert "memories" in data
        assert data["count"] >= 1

    def test_delete_memory(self, test_client):
        save_resp = test_client.post("/memory", json={
            "key": "del_me",
            "value": "delete_value",
            "category": "general",
        })
        mem_id = save_resp.json()["id"]
        del_resp = test_client.delete(f"/memory/{mem_id}")
        assert del_resp.status_code == 200

    def test_delete_nonexistent_memory(self, test_client):
        resp = test_client.delete("/memory/999999")
        assert resp.status_code == 404

    def test_invalid_category(self, test_client):
        resp = test_client.post("/memory", json={
            "key": "k",
            "value": "v",
            "category": "invalid_category",
        })
        assert resp.status_code == 422


class TestToolsEndpoints:
    def test_list_tools(self, test_client):
        resp = test_client.get("/tools")
        assert resp.status_code == 200
        data = resp.json()
        assert "tools" in data
        names = [t["name"] for t in data["tools"]]
        assert "calculator" in names


class TestCareerEndpoints:
    def test_career_guidance_question(self, test_client):
        resp = test_client.post("/career-guidance", json={
            "question": "How do I become an AI engineer?"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert len(data["answer"]) > 0

    def test_career_paths_endpoint(self, test_client):
        resp = test_client.get("/career-guidance/paths")
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True

    def test_cia_status_endpoint(self, test_client):
        resp = test_client.get("/career-guidance/status")
        assert resp.status_code == 200
        data = resp.json()
        assert "mode" in data


class TestSettingsEndpoints:
    def test_get_settings(self, test_client):
        resp = test_client.get("/settings")
        assert resp.status_code == 200
        data = resp.json()
        assert "settings" in data

    def test_update_setting(self, test_client):
        resp = test_client.post("/settings", json={
            "setting_key": "theme",
            "setting_value": "light",
        })
        assert resp.status_code == 200
        assert resp.json()["success"] is True
