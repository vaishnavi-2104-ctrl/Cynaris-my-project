"""
Chat API routes.
POST /chat — send a message, get AI response.
GET /history — list conversations.
DELETE /history — clear all conversations.
GET /history/{conversation_id}/messages — get messages for a conversation.
"""

import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from database import crud
from backend.schemas import ChatRequest, ChatResponse, HistoryResponse
from ai_engine.ollama_client import OllamaClient
from ai_engine.prompt_manager import PromptManager
from memory.short_term import ShortTermMemory
from memory.long_term import LongTermMemory
from tools.registry import ToolRegistry

logger = logging.getLogger(__name__)
router = APIRouter()

# Shared instances (stateless or lightweight)
_ollama = OllamaClient()
_prompt_mgr = PromptManager()
_ltm = LongTermMemory()
_tools = ToolRegistry()

# Simple in-memory session store: conversation_id -> ShortTermMemory
_sessions: dict[int, ShortTermMemory] = {}


def _get_or_create_session(conv_id: int) -> ShortTermMemory:
    if conv_id not in _sessions:
        stm = ShortTermMemory()
        stm.set_conversation(conv_id)
        _sessions[conv_id] = stm
    return _sessions[conv_id]


@router.post("/chat", response_model=ChatResponse, summary="Send a chat message")
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Send a user message to the selected Ollama model.
    Returns the AI response with optional tool call results.
    """
    # Create or reuse conversation
    if request.conversation_id:
        conv = crud.get_conversation(db, request.conversation_id)
        if not conv:
            raise HTTPException(status_code=404, detail=f"Conversation {request.conversation_id} not found")
    else:
        # Auto-title from first 50 chars of message
        title = request.message[:50] + ("..." if len(request.message) > 50 else "")
        conv = crud.create_conversation(
            db,
            title=title,
            model_name=request.model,
            system_prompt=request.system_prompt,
        )

    conversation_id = conv.id
    stm = _get_or_create_session(conversation_id)
    stm.set_conversation(conversation_id, request.model)

    # Load history if session is cold
    if stm.message_count == 0:
        db_messages = crud.get_messages(db, conversation_id)
        if db_messages:
            stm.load_from_db(db_messages)

    # --- Tool detection ---
    tool_used = None
    tool_result = None
    tool_context = ""

    if request.use_tools:
        tool_result = _tools.auto_execute(request.message)
        if tool_result:
            tool_used = _tools.detect_tool(request.message)
            tool_context = f"\n\n[Tool Result — {tool_used}]\n{tool_result.get('message', str(tool_result))}"

    # --- Memory context ---
    memory_context = ""
    if request.use_memory:
        memory_context = _ltm.get_context_for_query(request.message)

    # --- Build messages ---
    history = stm.get_for_llm(max_messages=20)
    messages = _prompt_mgr.build_messages(
        user_message=request.message + tool_context,
        conversation_history=history,
        system_prompt=request.system_prompt,
        memory_context=memory_context,
        max_history=20,
    )

    # --- Call Ollama ---
    response = _ollama.chat(
        model=request.model,
        messages=messages,
        temperature=request.temperature,
    )

    if response.get("error"):
        # Persist user message even if AI fails
        crud.add_message(db, conversation_id, "user", request.message)
        return ChatResponse(
            success=False,
            message=response["error"],
            model=request.model,
            conversation_id=conversation_id,
            error=response["error"],
        )

    ai_content = response["content"]

    # --- Persist to DB ---
    crud.add_message(db, conversation_id, "user", request.message)
    crud.add_message(db, conversation_id, "assistant", ai_content,
                     tool_calls={"tool": tool_used, "result": tool_result} if tool_used else None)

    # --- Update short-term memory ---
    stm.add_message("user", request.message)
    stm.add_message("assistant", ai_content)

    logger.info("Chat completed: conv=%d model=%s tool=%s", conversation_id, request.model, tool_used)

    return ChatResponse(
        success=True,
        message=ai_content,
        model=response.get("model", request.model),
        conversation_id=conversation_id,
        tool_used=tool_used,
        tool_result=tool_result,
    )


@router.get("/history", response_model=HistoryResponse, summary="Get conversation history")
def get_history(db: Session = Depends(get_db)):
    conversations = crud.get_all_conversations(db)
    items = []
    for c in conversations:
        msg_count = db.query(crud.Message).filter(
            crud.Message.conversation_id == c.id
        ).count() if hasattr(crud, "Message") else 0
        items.append({
            "id": c.id,
            "title": c.title,
            "model_name": c.model_name,
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat(),
            "message_count": msg_count,
        })
    return HistoryResponse(conversations=items, count=len(items))


@router.delete("/history", summary="Clear all conversation history")
def clear_history(db: Session = Depends(get_db)):
    count = crud.clear_all_conversations(db)
    _sessions.clear()
    return {"success": True, "cleared": count, "message": f"Cleared {count} conversations"}


@router.get("/history/{conversation_id}/messages", summary="Get messages for a conversation")
def get_conversation_messages(conversation_id: int, db: Session = Depends(get_db)):
    conv = crud.get_conversation(db, conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = crud.get_messages(db, conversation_id)
    return {
        "success": True,
        "conversation_id": conversation_id,
        "title": conv.title,
        "model": conv.model_name,
        "messages": [
            {"id": m.id, "role": m.role, "content": m.content,
             "created_at": m.created_at.isoformat()}
            for m in messages
        ],
        "count": len(messages),
    }
