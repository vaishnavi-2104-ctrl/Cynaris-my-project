"""Model management routes."""

from fastapi import APIRouter
from ai_engine.model_manager import ModelManager
from backend.schemas import ModelsResponse

router = APIRouter()
_manager = ModelManager()


@router.get("/models", response_model=ModelsResponse, summary="List available Ollama models")
def list_models():
    status = _manager.get_model_status()
    models = [{"name": m} for m in status["installed_models"]]
    return ModelsResponse(
        models=models,
        current_model=status["current_model"],
        ollama_online=status["server_status"] == "online",
    )


@router.post("/models/select", summary="Select the active model")
def select_model(model_name: str):
    result = _manager.set_model(model_name)
    return result


@router.get("/models/status", summary="Get model manager status")
def model_status():
    return _manager.get_model_status()


@router.post("/models/pull", summary="Pull/download a model")
def pull_model(model_name: str):
    from ai_engine.ollama_client import OllamaClient
    client = OllamaClient()
    return client.pull_model(model_name)
