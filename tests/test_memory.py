"""Tests for short-term and long-term memory."""

import pytest
from unittest.mock import patch, MagicMock
from memory.short_term import ShortTermMemory
from memory.long_term import LongTermMemory


class TestShortTermMemory:
    def setup_method(self):
        self.stm = ShortTermMemory(max_messages=10)

    def test_initial_state(self):
        assert self.stm.message_count == 0
        assert self.stm.messages == []

    def test_add_message(self):
        self.stm.add_message("user", "Hello")
        assert self.stm.message_count == 1
        assert self.stm.messages[0]["role"] == "user"

    def test_sliding_window(self):
        stm = ShortTermMemory(max_messages=5)
        for i in range(8):
            stm.add_message("user", f"Message {i}")
        assert stm.message_count == 5
        assert stm.messages[-1]["content"] == "Message 7"

    def test_clear(self):
        self.stm.add_message("user", "Test")
        self.stm.clear()
        assert self.stm.message_count == 0

    def test_get_for_llm(self):
        self.stm.add_message("user", "Hi")
        self.stm.add_message("assistant", "Hello!")
        llm_msgs = self.stm.get_for_llm()
        assert all("role" in m and "content" in m for m in llm_msgs)
        assert "timestamp" not in llm_msgs[0]

    def test_get_recent(self):
        for i in range(5):
            self.stm.add_message("user", f"msg {i}")
        recent = self.stm.get_recent(n=3)
        assert len(recent) == 3
        assert recent[-1]["content"] == "msg 4"

    def test_to_summary(self):
        self.stm.add_message("user", "What is Python?")
        self.stm.add_message("assistant", "Python is a programming language.")
        summary = self.stm.to_summary()
        assert "User" in summary
        assert "Assistant" in summary

    def test_load_from_db(self):
        mock_msg = MagicMock()
        mock_msg.role = "user"
        mock_msg.content = "Loaded from DB"
        mock_msg.created_at.isoformat.return_value = "2024-01-01T00:00:00"
        self.stm.load_from_db([mock_msg])
        assert self.stm.message_count == 1


class TestLongTermMemory:
    def test_save_and_retrieve(self, db_session):
        ltm = LongTermMemory()
        with patch("memory.long_term.SessionLocal", return_value=db_session):
            # Patch to use db_session directly
            from database.crud import save_memory, get_all_memories
            save_memory(db_session, key="test_key", value="test_value")
            memories = get_all_memories(db_session)
            assert any(m.key == "test_key" for m in memories)

    def test_refuse_credential_key(self, db_session):
        ltm = LongTermMemory()
        result = ltm.save(key="api_key", value="secret123", db=db_session)
        assert result["success"] is False
        assert "credential" in result["error"].lower()

    def test_save_valid_memory(self, db_session):
        ltm = LongTermMemory()
        result = ltm.save(key="language", value="Python", db=db_session)
        assert result["success"] is True
        assert result["key"] == "language"

    def test_get_all(self, db_session):
        ltm = LongTermMemory()
        ltm.save(key="k1", value="v1", db=db_session)
        ltm.save(key="k2", value="v2", db=db_session)
        all_memories = ltm.get_all(db=db_session)
        assert len(all_memories) >= 2

    def test_search(self, db_session):
        ltm = LongTermMemory()
        ltm.save(key="project_name", value="AI Assistant with Ollama", db=db_session)
        results = ltm.search("ollama", db=db_session)
        assert len(results) >= 1

    def test_delete(self, db_session):
        ltm = LongTermMemory()
        result = ltm.save(key="to_delete", value="will be deleted", db=db_session)
        mem_id = result["id"]
        delete_result = ltm.delete(mem_id, db=db_session)
        assert delete_result["success"] is True

    def test_clear_all(self, db_session):
        ltm = LongTermMemory()
        ltm.save(key="a", value="1", db=db_session)
        ltm.save(key="b", value="2", db=db_session)
        result = ltm.clear_all(db=db_session)
        assert result["success"] is True
        assert result["deleted"] >= 2
