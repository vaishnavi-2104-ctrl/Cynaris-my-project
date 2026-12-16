"""Pydantic response schemas for FastAPI endpoints."""

from typing import Optional, Any
from pydantic import BaseModel


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    success: bool = True
    status: str
    ollama_status: str
    ollama_url: str
    version: str
    models_available: list[str]


class ModelsResponse(BaseModel):
    success: bool = True
    models: list[dict]
    current_model: str
    ollama_online: bool


class ChatResponse(BaseModel):
    success: bool
    message: str
    model: str
    conversation_id: int
    tool_used: Optional[str] = None
    tool_result: Optional[dict] = None
    error: Optional[str] = None


class MemoryItem(BaseModel):
    id: int
    key: str
    value: str
    category: str
    tags: Optional[str] = None
    updated_at: str


class MemoryResponse(BaseModel):
    success: bool = True
    memories: list[MemoryItem]
    count: int


class MessageItem(BaseModel):
    id: int
    role: str
    content: str
    created_at: str


class ConversationItem(BaseModel):
    id: int
    title: str
    model_name: str
    created_at: str
    updated_at: str
    message_count: int


class HistoryResponse(BaseModel):
    success: bool = True
    conversations: list[ConversationItem]
    count: int


class ToolsResponse(BaseModel):
    success: bool = True
    tools: list[dict]


class SettingsResponse(BaseModel):
    success: bool = True
    settings: dict[str, str]


class CareerResponse(BaseModel):
    success: bool
    mode: str
    answer: str
    data: Optional[dict] = None
    error: Optional[str] = None
