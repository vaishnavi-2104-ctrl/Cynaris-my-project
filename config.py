"""
Application configuration loaded from environment variables.
Uses pydantic-settings for validation and .env file support.
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Ollama
    ollama_base_url: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    ollama_default_model: str = Field(default="llama3", env="OLLAMA_DEFAULT_MODEL")
    ollama_timeout: int = Field(default=120, env="OLLAMA_TIMEOUT")

    # Backend
    backend_host: str = Field(default="127.0.0.1", env="BACKEND_HOST")
    backend_port: int = Field(default=8000, env="BACKEND_PORT")
    debug: bool = Field(default=True, env="DEBUG")

    # Database
    database_path: str = Field(default="./data/db/assistant.db", env="DATABASE_PATH")

    # CIA Integration
    cia_mode: str = Field(default="mock", env="CIA_MODE")
    cia_api_base_url: str = Field(default="https://api.cia-career.example.com", env="CIA_API_BASE_URL")
    cia_api_key: str = Field(default="", env="CIA_API_KEY")
    cia_api_timeout: int = Field(default=30, env="CIA_API_TIMEOUT")

    # Web Search
    search_mode: str = Field(default="mock", env="SEARCH_MODE")
    search_api_key: str = Field(default="", env="SEARCH_API_KEY")

    # App
    app_title: str = Field(default="Local AI Assistant", env="APP_TITLE")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}

    @property
    def database_url(self) -> str:
        db_path = Path(self.database_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_path.resolve()}"

    @property
    def supported_models(self) -> list[str]:
        return ["llama3", "mistral", "llama3:8b", "llama3:70b", "mistral:7b"]


# Singleton settings instance
settings = Settings()
