"""
CRUD operations for all database models.
All functions accept a SQLAlchemy Session and return ORM objects or lists.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session

from .models import Conversation, Message, UserMemory, UserSettings


# ------------------------------------------------------------------ #
#  Conversations
# ------------------------------------------------------------------ #

def create_conversation(db: Session, title: str = "New Conversation",
                        model_name: str = "llama3",
                        system_prompt: Optional[str] = None) -> Conversation:
    conv = Conversation(title=title, model_name=model_name, system_prompt=system_prompt)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def get_conversation(db: Session, conversation_id: int) -> Optional[Conversation]:
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()


def get_all_conversations(db: Session, limit: int = 50) -> list[Conversation]:
    return (db.query(Conversation)
            .filter(Conversation.is_active == True)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .all())


def update_conversation_title(db: Session, conversation_id: int, title: str) -> Optional[Conversation]:
    conv = get_conversation(db, conversation_id)
    if conv:
        conv.title = title
        conv.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(conv)
    return conv


def delete_conversation(db: Session, conversation_id: int) -> bool:
    conv = get_conversation(db, conversation_id)
    if conv:
        conv.is_active = False
        db.commit()
        return True
    return False


def clear_all_conversations(db: Session) -> int:
    count = db.query(Conversation).filter(Conversation.is_active == True).count()
    db.query(Conversation).update({"is_active": False})
    db.commit()
    return count


# ------------------------------------------------------------------ #
#  Messages
# ------------------------------------------------------------------ #

def add_message(db: Session, conversation_id: int, role: str,
                content: str, tool_calls: Optional[dict] = None) -> Message:
    msg = Message(conversation_id=conversation_id, role=role,
                  content=content, tool_calls=tool_calls)
    db.add(msg)
    # bump conversation updated_at
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if conv:
        conv.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(msg)
    return msg


def get_messages(db: Session, conversation_id: int,
                 limit: int = 100) -> list[Message]:
    return (db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
            .limit(limit)
            .all())


def delete_messages_for_conversation(db: Session, conversation_id: int) -> int:
    count = (db.query(Message)
             .filter(Message.conversation_id == conversation_id)
             .count())
    db.query(Message).filter(Message.conversation_id == conversation_id).delete()
    db.commit()
    return count


# ------------------------------------------------------------------ #
#  UserMemory
# ------------------------------------------------------------------ #

def save_memory(db: Session, key: str, value: str,
                category: str = "general",
                tags: Optional[str] = None) -> UserMemory:
    existing = db.query(UserMemory).filter(UserMemory.key == key).first()
    if existing:
        existing.value = value
        existing.category = category
        existing.tags = tags
        existing.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing
    mem = UserMemory(key=key, value=value, category=category, tags=tags)
    db.add(mem)
    db.commit()
    db.refresh(mem)
    return mem


def get_memory(db: Session, memory_id: int) -> Optional[UserMemory]:
    return db.query(UserMemory).filter(UserMemory.id == memory_id).first()


def get_all_memories(db: Session, category: Optional[str] = None) -> list[UserMemory]:
    q = db.query(UserMemory)
    if category:
        q = q.filter(UserMemory.category == category)
    return q.order_by(UserMemory.updated_at.desc()).all()


def search_memories(db: Session, query: str) -> list[UserMemory]:
    pattern = f"%{query}%"
    return (db.query(UserMemory)
            .filter(
                (UserMemory.key.ilike(pattern)) |
                (UserMemory.value.ilike(pattern)) |
                (UserMemory.tags.ilike(pattern))
            )
            .all())


def delete_memory(db: Session, memory_id: int) -> bool:
    mem = get_memory(db, memory_id)
    if mem:
        db.delete(mem)
        db.commit()
        return True
    return False


def clear_all_memories(db: Session) -> int:
    count = db.query(UserMemory).count()
    db.query(UserMemory).delete()
    db.commit()
    return count


# ------------------------------------------------------------------ #
#  UserSettings
# ------------------------------------------------------------------ #

def get_setting(db: Session, key: str) -> Optional[str]:
    s = db.query(UserSettings).filter(UserSettings.setting_key == key).first()
    return s.setting_value if s else None


def set_setting(db: Session, key: str, value: str,
                description: Optional[str] = None) -> UserSettings:
    s = db.query(UserSettings).filter(UserSettings.setting_key == key).first()
    if s:
        s.setting_value = value
        if description:
            s.description = description
        s.updated_at = datetime.utcnow()
    else:
        s = UserSettings(setting_key=key, setting_value=value, description=description)
        db.add(s)
    db.commit()
    db.refresh(s)
    return s


def get_all_settings(db: Session) -> dict[str, str]:
    rows = db.query(UserSettings).all()
    return {row.setting_key: row.setting_value for row in rows}
