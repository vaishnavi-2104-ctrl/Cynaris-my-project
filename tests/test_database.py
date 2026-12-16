"""Tests for database CRUD operations — uses in-memory SQLite."""

import pytest
from database.crud import (
    create_conversation, get_conversation, get_all_conversations,
    delete_conversation, clear_all_conversations,
    add_message, get_messages, delete_messages_for_conversation,
    save_memory, get_all_memories, search_memories, delete_memory, clear_all_memories,
    get_setting, set_setting, get_all_settings,
)
from database.database import init_db


class TestConversations:
    def test_create_conversation(self, db_session):
        conv = create_conversation(db_session, title="Test Chat", model_name="llama3")
        assert conv.id is not None
        assert conv.title == "Test Chat"
        assert conv.model_name == "llama3"

    def test_get_conversation(self, db_session):
        conv = create_conversation(db_session, title="Fetch Me")
        fetched = get_conversation(db_session, conv.id)
        assert fetched is not None
        assert fetched.title == "Fetch Me"

    def test_get_all_conversations(self, db_session):
        create_conversation(db_session, title="Conv1")
        create_conversation(db_session, title="Conv2")
        all_convs = get_all_conversations(db_session)
        assert len(all_convs) >= 2

    def test_delete_conversation(self, db_session):
        conv = create_conversation(db_session, title="Delete Me")
        result = delete_conversation(db_session, conv.id)
        assert result is True
        fetched = get_conversation(db_session, conv.id)
        assert fetched.is_active is False

    def test_clear_all_conversations(self, db_session):
        create_conversation(db_session, title="A")
        create_conversation(db_session, title="B")
        count = clear_all_conversations(db_session)
        assert count >= 2


class TestMessages:
    def test_add_and_get_messages(self, db_session):
        conv = create_conversation(db_session)
        msg = add_message(db_session, conv.id, "user", "Hello!")
        assert msg.id is not None
        assert msg.role == "user"
        messages = get_messages(db_session, conv.id)
        assert len(messages) == 1

    def test_multiple_messages_ordered(self, db_session):
        conv = create_conversation(db_session)
        add_message(db_session, conv.id, "user", "First")
        add_message(db_session, conv.id, "assistant", "Second")
        add_message(db_session, conv.id, "user", "Third")
        messages = get_messages(db_session, conv.id)
        assert messages[0].content == "First"
        assert messages[2].content == "Third"

    def test_delete_messages(self, db_session):
        conv = create_conversation(db_session)
        add_message(db_session, conv.id, "user", "Delete me")
        count = delete_messages_for_conversation(db_session, conv.id)
        assert count >= 1
        remaining = get_messages(db_session, conv.id)
        assert len(remaining) == 0


class TestUserMemory:
    def test_save_and_retrieve_memory(self, db_session):
        mem = save_memory(db_session, key="language", value="Python", category="preference")
        assert mem.id is not None
        assert mem.key == "language"

    def test_update_existing_memory(self, db_session):
        save_memory(db_session, key="lang", value="Python")
        updated = save_memory(db_session, key="lang", value="Rust")
        assert updated.value == "Rust"
        # Should not create duplicate
        all_mems = get_all_memories(db_session)
        lang_mems = [m for m in all_mems if m.key == "lang"]
        assert len(lang_mems) == 1

    def test_search_memories(self, db_session):
        save_memory(db_session, key="project", value="AI assistant with Ollama")
        save_memory(db_session, key="hobby", value="Reading books")
        results = search_memories(db_session, "ollama")
        assert len(results) >= 1
        assert results[0].key == "project"

    def test_delete_memory(self, db_session):
        mem = save_memory(db_session, key="temp_key", value="temp_value")
        success = delete_memory(db_session, mem.id)
        assert success is True
        all_mems = get_all_memories(db_session)
        assert not any(m.id == mem.id for m in all_mems)

    def test_clear_all_memories(self, db_session):
        save_memory(db_session, key="k1", value="v1")
        save_memory(db_session, key="k2", value="v2")
        count = clear_all_memories(db_session)
        assert count >= 2
        assert len(get_all_memories(db_session)) == 0


class TestUserSettings:
    def test_set_and_get_setting(self, db_session):
        set_setting(db_session, "theme", "dark")
        value = get_setting(db_session, "theme")
        assert value == "dark"

    def test_update_existing_setting(self, db_session):
        set_setting(db_session, "model", "llama3")
        set_setting(db_session, "model", "mistral")
        value = get_setting(db_session, "model")
        assert value == "mistral"

    def test_get_nonexistent_setting(self, db_session):
        result = get_setting(db_session, "nonexistent_key_xyz")
        assert result is None

    def test_get_all_settings(self, db_session):
        set_setting(db_session, "k1", "v1")
        set_setting(db_session, "k2", "v2")
        all_settings = get_all_settings(db_session)
        assert "k1" in all_settings
        assert all_settings["k2"] == "v2"
