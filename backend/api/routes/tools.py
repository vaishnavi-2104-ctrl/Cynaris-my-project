"""Tool registry routes."""

from fastapi import APIRouter
from tools.registry import ToolRegistry
from backend.schemas import ToolsResponse

router = APIRouter()
_registry = ToolRegistry()


@router.get("/tools", response_model=ToolsResponse, summary="List available tools")
def list_tools():
    return ToolsResponse(tools=_registry.all_tools())


@router.post("/tools/execute", summary="Execute a tool directly")
def execute_tool(tool_name: str, params: dict = None):
    result = _registry.execute(tool_name, **(params or {}))
    return result
