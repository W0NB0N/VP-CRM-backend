from typing import List, Dict
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.setting import Setting
from app.schemas.core import Setting as SettingSchema, SettingCreate
from app.routers.auth import get_current_admin
from app.config import settings as app_settings
import os
import shutil
from datetime import datetime

router = APIRouter(
    prefix="/settings",
    tags=["settings"],
    dependencies=[Depends(get_current_admin)]
)

@router.get("/", response_model=List[SettingSchema])
def get_settings(db: Session = Depends(get_db)):
    return db.query(Setting).all()

@router.post("/", response_model=List[SettingSchema])
def update_settings(settings: List[SettingCreate], db: Session = Depends(get_db)):
    updated_settings = []
    for s in settings:
        db_setting = db.query(Setting).filter(Setting.key == s.key).first()
        if db_setting:
            db_setting.value = s.value
        else:
            db_setting = Setting(key=s.key, value=s.value)
            db.add(db_setting)
        updated_settings.append(db_setting)
    
    db.commit()
    # Refresh all
    return updated_settings

@router.get("/backup")
def download_backup():
    # Database is in DATA_DIR
    db_path = app_settings.DATA_DIR / "vision_point.db"
    
    if not os.path.exists(db_path):
        raise HTTPException(status_code=404, detail="Database file not found")
        
    backup_dir = app_settings.DATA_DIR / "backups"
    os.makedirs(backup_dir, exist_ok=True)
    
    import pytz
    ist = pytz.timezone('Asia/Kolkata')
    backup_filename = f"backup_vision_point_{datetime.now(ist).strftime('%Y%m%d_%H%M%S')}.db"
    backup_path = backup_dir / backup_filename
    
    shutil.copy2(db_path, backup_path)
    
    return FileResponse(path=backup_path, filename=backup_filename, media_type='application/octet-stream')
