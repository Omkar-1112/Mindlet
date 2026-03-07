from fastapi import APIRouter, Depends, HTTPException
from database.mongodb import get_database
from typing import List

router = APIRouter()

@router.get("/user/{user_id}")
async def get_user_analytics(user_id: str, db = Depends(get_database)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    user_data = await db["users"].find_one({"user_id": user_id})
    if not user_data:
        # Return default if not exists
        return {
            "level": 1,
            "xp": 0,
            "focus_today": "0h 0m",
            "missions_completed": 0,
            "distractions_avoided": 0
        }
    
    # Remove MongoDB's internal _id
    user_data.pop('_id', None)
    return user_data

@router.post("/user/{user_id}/xp")
async def add_user_xp(user_id: str, xp_amount: int, db = Depends(get_database)):
    if db is None:
        raise HTTPException(status_code=500)
        
    result = await db["users"].update_one(
        {"user_id": user_id},
        {"$inc": {"xp": xp_amount, "missions_completed": 1}},
        upsert=True
    )
    
    return {"status": "success", "xp_added": xp_amount}
