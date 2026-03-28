from fastapi import APIRouter, Depends, HTTPException
from database.mongodb import get_database
from security import get_current_user
from typing import List
from datetime import datetime, timedelta
from llm.groq_client import generate_weekly_insights

router = APIRouter()
 
def parse_duration_to_minutes(d: str) -> int:
    """Helper to convert strings like '30m', '1h', '2h 15m' to minutes."""
    if not d:
        return 0
    d = d.lower().strip()
    total = 0
    try:
        if 'h' in d:
            parts = d.split('h')
            hours_part = parts[0].strip()
            if hours_part:
                total += int(hours_part) * 60
            if len(parts) > 1 and 'm' in parts[1]:
                minutes_part = parts[1].replace('m', '').strip()
                if minutes_part:
                    total += int(minutes_part)
        elif 'm' in d:
            minutes_part = d.replace('m', '').strip()
            if minutes_part:
                total += int(minutes_part)
        else:
            # Fallback for just numbers
            total = int(d)
    except Exception:
        pass
    return total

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
    
    # Calculate level dynamically based on XP
    xp = user_data.get("xp", 0)
    level = (xp // 100) + 1
    user_data["level"] = level
    
    # Calculate focus today
    start_of_day = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    focus_pipeline = [
        {"$match": {"user_id": user_id, "timestamp": {"$gte": start_of_day}}},
        {"$group": {"_id": "$prediction", "count": {"$sum": 1}}}
    ]
    focus_cursor = db["focus_history"].aggregate(focus_pipeline)
    focus_results = await focus_cursor.to_list(length=10)
    
    focus_minutes = 0
    distracted_minutes = 0
    for r in focus_results:
        if r["_id"] == 0: focus_minutes = r["count"] * 5
        elif r["_id"] == 1: distracted_minutes = r["count"] * 5
        
    user_data["focus_today"] = f"{focus_minutes // 60}h {focus_minutes % 60}m"
    user_data["distracted_today_minutes"] = distracted_minutes
    
    # Count and Sum missions completed today
    cursor = db["task_logs"].find({
        "user_id": user_id,
        "completed": True,
        "created_at": {"$gte": start_of_day}
    })
    completed_tasks = await cursor.to_list(length=100)
    
    task_focus_minutes = sum(parse_duration_to_minutes(t.get("duration", "0m")) for t in completed_tasks)
    total_focus_minutes = focus_minutes + task_focus_minutes
    
    user_data["missions_completed"] = len(completed_tasks)
    user_data["focus_today"] = f"{total_focus_minutes // 60}h {total_focus_minutes % 60}m"
    user_data["focus_today_minutes"] = total_focus_minutes
    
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

@router.get("/user-state")
async def get_user_state(db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    # 1. Get Profile & Stats
    user_data = await db["users"].find_one({"user_id": current_user})
    if not user_data:
        user_data = {
            "user_id": current_user,
            "role": "Professional",
            "goal": "Improve Focus",
            "xp": 0,
            "level": 1,
            "streak": 0,
            "missions_completed": 0
        }
    else:
        user_data.pop('_id', None)
        user_data.pop('hashed_password', None)
        
        # Calculate level dynamically if not stored
        xp = user_data.get("xp", 0)
        user_data["level"] = user_data.get("level", (xp // 100) + 1)
        
    # 2. Daily Focus (Today)
    start_of_day = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    focus_pipeline = [
        {"$match": {"user_id": current_user, "timestamp": {"$gte": start_of_day}}},
        {"$group": {"_id": "$prediction", "count": {"$sum": 1}}}
    ]
    focus_cursor = db["focus_history"].aggregate(focus_pipeline)
    focus_results = await focus_cursor.to_list(length=10)
    
    focus_minutes = 0
    for r in focus_results:
        if r["_id"] == 0: focus_minutes = r["count"] * 5
        
    # 3. Get Today's Tasks & Sum completed durations
    task_cursor = db["task_logs"].find({
        "user_id": current_user,
        "created_at": {"$gte": start_of_day}
    })
    tasks = await task_cursor.to_list(length=20)
    
    completed_task_minutes = 0
    for t in tasks:
        if "_id" in t:
            t["_id"] = str(t["_id"])
        if t.get("completed"):
            completed_task_minutes += parse_duration_to_minutes(t.get("duration", "0m"))
            
    total_focus_minutes = focus_minutes + completed_task_minutes
    
    user_data["focus_today"] = f"{total_focus_minutes // 60}h {total_focus_minutes % 60}m"
    user_data["focus_today_minutes"] = total_focus_minutes
    
    # 4. Weekly Insight (cached for 1 hour ideally, but simple for now)
    # We can skip full aggregate for user-state to keep it fast, or include it
    
    return {
        "profile": {
            "name": user_data.get("user_id"),
            "role": user_data.get("role"),
            "goal": user_data.get("goal")
        },
        "stats": {
            "xp": user_data.get("xp", 0),
            "level": user_data.get("level", 1),
            "streak": user_data.get("streak", 0),
            "focus_today": user_data["focus_today"],
            "missions_completed": user_data.get("missions_completed", 0)
        },
        "tasks": tasks
    }
