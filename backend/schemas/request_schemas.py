"""Pydantic request schemas for FastAPI endpoints."""

from typing import Optional
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000, description="User message")
    model: str = Field(default="llama3", description="Ollama model name")
    conversation_id: Optional[int] = Field(default=None, description="Existing conversation ID")
    system_prompt: Optional[str] = Field(default=None, max_length=5000)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    use_tools: bool = Field(default=True, description="Enable auto tool detection")
    use_memory: bool = Field(default=True, description="Inject relevant memory context")

    @field_validator("model")
    @classmethod
    def model_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Model name cannot be empty")
        return v.strip()


class MemoryRequest(BaseModel):
    key: str = Field(..., min_length=1, max_length=255)
    value: str = Field(..., min_length=1, max_length=5000)
    category: str = Field(default="general")
    tags: Optional[str] = Field(default=None, max_length=500)

    @field_validator("category")
    @classmethod
    def valid_category(cls, v: str) -> str:
        allowed = {"preference", "project", "skill", "career", "general"}
        if v not in allowed:
            raise ValueError(f"Category must be one of: {allowed}")
        return v


class SettingsRequest(BaseModel):
    setting_key: str = Field(..., min_length=1, max_length=255)
    setting_value: str = Field(..., min_length=0, max_length=10000)
    description: Optional[str] = Field(default=None, max_length=500)


class CareerRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    current_skills: Optional[list[str]] = Field(default=None)
    target_role: Optional[str] = Field(default=None, max_length=200)
    resume_text: Optional[str] = Field(default=None, max_length=20000)
