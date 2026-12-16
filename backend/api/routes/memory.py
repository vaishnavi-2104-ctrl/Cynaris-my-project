"""Memory management routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from database import crud
from backend.schemas import MemoryRequest, MemoryResponse

router = APIRouter()


@router.get("/memory", response_model=MemoryResponse, summary="Retrieve all saved memories")
def get_memories(category: str = None, db: Session = Depends(get_db)):
    memories = crud.get_all_memories(db, category=category)
    items = [
        {
            "id": m.id,
            "key": m.key,
            "value": m.value,
            "category": m.category,
            "tags": m.tags,
            "updated_at": m.updated_at.isoformat(),
        }
        for m in memories
    ]
    return MemoryResponse(memories=items, count=len(items))


@router.post("/memory", summary="Save a memory entry")
def save_memory(request: MemoryRequest, db: Session = Depends(get_db)):
    mem = crud.save_memory(
        db,
        key=request.key,
        value=request.value,
        category=request.category,
        tags=request.tags,
    )
    return {
        "success": True,
        "id": mem.id,
        "key": mem.key,
        "message": f"Memory '{mem.key}' saved successfully",
    }


@router.delete("/memory/{memory_id}", summary="Delete a memory entry")
def delete_memory(memory_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_memory(db, memory_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Memory {memory_id} not found")
    return {"success": True, "deleted_id": memory_id}


@router.delete("/memory", summary="Clear all memories")
def clear_memories(db: Session = Depends(get_db)):
    count = crud.clear_all_memories(db)
    return {"success": True, "deleted": count, "message": f"Cleared {count} memory entries"}


@router.get("/memory/search", summary="Search memories")
def search_memories(q: str, db: Session = Depends(get_db)):
    memories = crud.search_memories(db, q)
    items = [
        {"id": m.id, "key": m.key, "value": m.value, "category": m.category}
        for m in memories
    ]
    return {"success": True, "results": items, "count": len(items)}
