from fastapi import APIRouter, Depends, HTTPException
from database.mongodb import get_database
from security import get_current_user
from datetime import datetime
from llm.groq_client import generate_daily_tasks
from typing import List, Dict, Any
import uuid

router = APIRouter()

@router.post("/generate", response_model=Dict[str, Any])
async def generate_user_tasks(db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    user_data = await db["users"].find_one({"user_id": current_user})
    if not user_data:
        raise HTTPException(status_code=404, detail="User profile not found")
        
    # Call LLM to generate personalized tasks
    tasks = await generate_daily_tasks(user_data)
    
    # Store tasks in the database
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Enrich tasks with IDs and persistence metadata
    formatted_tasks = []
    for t in tasks:
        task_obj = {
            "id": str(uuid.uuid4()),
            "user_id": current_user,
            "title": t.get("title", "Untitled Task"),
            "duration": t.get("duration", "30m"),
            "type": t.get("type", "Deep Work"),
            "completed": False,
            "created_at": datetime.utcnow()
        }
        formatted_tasks.append(task_obj)
        
    # Clear existing tasks for today before inserting new ones (optional, for refresh)
    await db["task_logs"].delete_many({
        "user_id": current_user,
        "created_at": {"$gte": today_start}
    })
    
    if formatted_tasks:
        await db["task_logs"].insert_many(formatted_tasks)
        # Convert _id to string for JSON serialization
        for t in formatted_tasks:
            if "_id" in t:
                t["_id"] = str(t["_id"])
        
    return {"tasks": formatted_tasks}
 
@router.post("/custom", response_model=Dict[str, Any])
async def add_custom_task(
    payload: Dict[str, str], 
    db = Depends(get_database), 
    current_user: str = Depends(get_current_user)
):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
    
    title = payload.get("title", "Untitled Task")
    duration = payload.get("duration", "30m")
    task_type = payload.get("type", "Custom")
    
    task_obj = {
        "id": str(uuid.uuid4()),
        "user_id": current_user,
        "title": title,
        "duration": duration,
        "type": task_type,
        "completed": False,
        "created_at": datetime.utcnow()
    }
    
    await db["task_logs"].insert_one(task_obj)
    
    # Clean up for response
    if "_id" in task_obj:
        task_obj["_id"] = str(task_obj["_id"])
        
    return {"task": task_obj}

@router.delete("/{task_id}")
async def delete_task(
    task_id: str, 
    db = Depends(get_database), 
    current_user: str = Depends(get_current_user)
):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    result = await db["task_logs"].delete_one({"id": task_id, "user_id": current_user})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
        
    return {"message": "Task destroyed."}

@router.get("/daily", response_model=Dict[str, Any])
async def get_daily_tasks(db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    cursor = db["task_logs"].find({
        "user_id": current_user,
        "created_at": {"$gte": today_start}
    })
    tasks = await cursor.to_list(length=20)
    
    for t in tasks:
        t["_id"] = str(t["_id"])
        
    return {"tasks": tasks}

@router.patch("/{task_id}/complete")
async def complete_task(task_id: str, db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    result = await db["task_logs"].update_one(
        {"id": task_id, "user_id": current_user},
        {"$set": {"completed": True, "completed_at": datetime.utcnow()}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Task not found or already completed")
        
    # Award XP for completion (25 XP per task) and compute level
    user = await db["users"].find_one({"user_id": current_user})
    current_xp = user.get("xp", 0) + 25
    new_level = max(1, current_xp // 100)  # Level up every 100 XP
    
    await db["users"].update_one(
        {"user_id": current_user},
        {"$set": {"xp": current_xp, "level": new_level},
         "$inc": {"missions_completed": 1}}
    )
    
    return {"message": "Task completed! +25 XP awarded.", "xp": current_xp, "level": new_level}


@router.get("/profile", response_model=Dict[str, Any])
async def get_user_profile(db = Depends(get_database), current_user: str = Depends(get_current_user)):
    """Returns the current user's profile for display in the app (role, goal, XP, level, streak)."""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
    
    user = await db["users"].find_one({"user_id": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    xp = user.get("xp", 0)
    level = user.get("level", max(1, xp // 100))
    
    return {
        "user_id": user.get("user_id", current_user),
        "role": user.get("role", "Professional"),
        "goal": user.get("goal", "Improve Focus & Productivity"),
        "xp": xp,
        "level": level,
        "streak": user.get("streak", 0),
        "missions_completed": user.get("missions_completed", 0)
    }
