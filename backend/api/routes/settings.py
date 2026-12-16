"""Settings routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db
from database import crud
from backend.schemas import SettingsRequest, SettingsResponse

router = APIRouter()


@router.get("/settings", response_model=SettingsResponse, summary="Get all settings")
def get_settings(db: Session = Depends(get_db)):
    settings_dict = crud.get_all_settings(db)
    return SettingsResponse(settings=settings_dict)


@router.post("/settings", summary="Update a setting")
def update_setting(request: SettingsRequest, db: Session = Depends(get_db)):
    s = crud.set_setting(db, request.setting_key, request.setting_value, request.description)
    return {
        "success": True,
        "key": s.setting_key,
        "value": s.setting_value,
        "message": f"Setting '{s.setting_key}' updated",
    }


@router.get("/settings/{key}", summary="Get a single setting")
def get_setting(key: str, db: Session = Depends(get_db)):
    value = crud.get_setting(db, key)
    if value is None:
        return {"success": False, "error": f"Setting '{key}' not found"}
    return {"success": True, "key": key, "value": value}
