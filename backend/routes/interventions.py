from fastapi import APIRouter, Depends, HTTPException
from database.mongodb import get_database
from security import get_current_user
from schemas.feature_packet import PredictionResponse
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class InterventionResult(BaseModel):
    user_id: str
    task_title: str
    selected_option: str
    correct_option: str
    success: bool

@router.post("/validate")
async def validate_intervention(result: InterventionResult, db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    # Log the result
    log_entry = result.model_dump()
    from datetime import datetime
    log_entry["timestamp"] = datetime.utcnow()
    
    await db["task_logs"].insert_one(log_entry)
    
    # Award XP if successful
    xp_awarded = 0
    if result.success:
        xp_awarded = 50
        await db["users"].update_one(
            {"user_id": result.user_id},
            {"$inc": {"xp": xp_awarded, "missions_completed": 1, "distractions_avoided": 1}},
            upsert=True
        )
        
    return {
        "status": "success",
        "xp_awarded": xp_awarded,
        "message": "Task validation logged."
    }
