from fastapi import APIRouter, Depends, HTTPException
from database.mongodb import get_database
from security import get_current_user
from typing import List
from datetime import datetime, timedelta
from llm.groq_client import generate_weekly_insights

router = APIRouter()

@router.get("/user/{user_id}/daily_focus")
async def get_daily_focus(user_id: str, db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    # Calculate start of the day
    start_of_day = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Aggregate focus history for the user today
    pipeline = [
        {"$match": {
            "user_id": user_id,
            "timestamp": {"$gte": start_of_day}
        }},
        {"$group": {
            "_id": "$prediction",
            "count": {"$sum": 1}
        }}
    ]
    
    cursor = db["focus_history"].aggregate(pipeline)
    results = await cursor.to_list(length=10)
    
    productive_intervals = 0
    distracted_intervals = 0
    
    for r in results:
        if r["_id"] == 0:
            productive_intervals = r["count"]
        elif r["_id"] == 1:
            distracted_intervals = r["count"]
            
    # Each interval represents a 5-minute snapshot (assuming continuous tracking)
    # This is an approximation; in a real app we'd track exact session boundaries
    focus_minutes = productive_intervals * 5
    distracted_minutes = distracted_intervals * 5
    
    hours = focus_minutes // 60
    minutes = focus_minutes % 60
    
    return {
        "focus_today_minutes": focus_minutes,
        "distracted_today_minutes": distracted_minutes,
        "focus_today_string": f"{hours}h {minutes}m"
    }

@router.get("/user/{user_id}")
async def get_user_analytics(user_id: str, db = Depends(get_database), current_user: str = Depends(get_current_user)):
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
    
    # Calculate level dynamically based on XP (e.g., 1 level per 100 XP)
    xp = user_data.get("xp", 0)
    level = (xp // 100) + 1
    user_data["level"] = level
    
    # Ensure all required gamification fields exist
    user_data.setdefault("xp", 0)
    user_data.setdefault("missions_completed", 0)
    user_data.setdefault("distractions_avoided", 0)
    
    # Add a formatted focus_today string (fetching from the daily_focus logic could be done here, 
    # but for simplicity we'll let the frontend call /daily_focus separately or provide a mocked string here)
    user_data.setdefault("focus_today", "0h 0m")
    
    return user_data

@router.post("/user/{user_id}/xp")
async def add_user_xp(user_id: str, xp_amount: int, db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500)
        
    result = await db["users"].update_one(
        {"user_id": user_id},
        {"$inc": {"xp": xp_amount, "missions_completed": 1}},
        upsert=True
    )
    
    return {"status": "success", "xp_added": xp_amount}

@router.get("/user/{user_id}/weekly_insights")
async def get_weekly_insights(user_id: str, db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    # Calculate start of the week (7 days ago)
    start_of_week = datetime.utcnow() - timedelta(days=7)
    
    # Simple aggregation of their productivity logic
    pipeline = [
        {"$match": {
            "user_id": user_id,
            "timestamp": {"$gte": start_of_week}
        }},
        {"$group": {
            "_id": "$prediction",
            "count": {"$sum": 1}
        }}
    ]
    
    cursor = db["focus_history"].aggregate(pipeline)
    results = await cursor.to_list(length=10)
    
    productive_intervals = 0
    distracted_intervals = 0
    
    for r in results:
        if r["_id"] == 0:
            productive_intervals = r["count"]
        elif r["_id"] == 1:
            distracted_intervals = r["count"]
            
    focus_minutes = productive_intervals * 5
    distracted_minutes = distracted_intervals * 5

    analytics_data = {
        "focus_time_weekly_minutes": focus_minutes,
        "distracted_time_weekly_minutes": distracted_minutes,
        "total_active_minutes": focus_minutes + distracted_minutes,
    }

    # Pass logic to Groq LLM
    llm_response = await generate_weekly_insights(analytics_data)
    
    return {
        "metrics": analytics_data,
        "insight": llm_response.get("insight", "Stay focused!")
    }
