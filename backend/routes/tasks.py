from fastapi import APIRouter, Depends, HTTPException
from database.mongodb import get_database
from security import get_current_user
from datetime import datetime, timedelta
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

@router.post("/{task_id}/start")
async def start_task(task_id: str, db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    result = await db["task_logs"].update_one(
        {"id": task_id, "user_id": current_user},
        {"$set": {"status": "in_progress", "start_time": datetime.utcnow()}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Task not found or unable to start")
        
    return {"message": "Task started", "start_time": datetime.utcnow()}

@router.patch("/{task_id}/complete")
async def complete_task(task_id: str, db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    task = await db["task_logs"].find_one({"id": task_id, "user_id": current_user})
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
        
    if task.get("completed"):
        raise HTTPException(status_code=400, detail="Task already completed")
        
    # Time-lock verification
    if task.get("status") != "in_progress" or "start_time" not in task:
        raise HTTPException(status_code=400, detail="Task must be started before completing")
        
    duration_str = task.get("duration", "30m")
    duration_minutes = 30
    try:
        if duration_str.endswith('m'):
            duration_minutes = int(duration_str[:-1])
        elif duration_str.endswith('h'):
            duration_minutes = int(float(duration_str[:-1]) * 60)
    except:
        pass
        
    # Bypass this time-lock constraint only if duration is incredibly small or for debugging, 
    # but strictly enforce the user's rule: "Users must complete the full duration before receiving rewards".
    elapsed_minutes = (datetime.utcnow() - task["start_time"]).total_seconds() / 60
    # In a fully strict mode, 'elapsed_minutes < duration_minutes'. 
    # We add a small 5-second leeway (.08 mins) for rounding errors from animations.
    if elapsed_minutes < (duration_minutes - 0.08):
        raise HTTPException(status_code=400, detail=f"Timer not yet complete. Only {int(elapsed_minutes)} of {duration_minutes} minutes passed.")
        
    result = await db["task_logs"].update_one(
        {"id": task_id, "user_id": current_user},
        {"$set": {"completed": True, "completed_at": datetime.utcnow(), "status": "completed"}}
    )
    
    # Insert focus history
    await db["focus_history"].insert_one({
        "user_id": current_user,
        "task_id": task_id,
        "duration_minutes": duration_minutes,
        "created_at": datetime.utcnow()
    })
    
    # Award XP based on duration (10 XP base + 1 XP per minute)
    user = await db["users"].find_one({"user_id": current_user})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    xp_bonus = 10 + duration_minutes
    current_xp = user.get("xp", 0) + xp_bonus
    new_level = max(1, current_xp // 100)  # Level up every 100 XP

    # ── Focus Streak Logic ─────────────────────────────────────────────────────
    today = datetime.utcnow().date()
    yesterday = today - timedelta(days=1)
    
    last_focus_str = user.get("last_focus_date")
    current_streak = user.get("streak", 0)
    
    new_streak = current_streak
    if not last_focus_str:
        new_streak = 1
    else:
        last_focus_date = datetime.strptime(last_focus_str, "%Y-%m-%d").date()
        if last_focus_date == yesterday:
            new_streak += 1
        elif last_focus_date < yesterday:
            new_streak = 1
        # if last_focus_date == today, streak stays the same
            
    await db["users"].update_one(
        {"user_id": current_user},
        {"$set": {
            "xp": current_xp, 
            "level": new_level, 
            "streak": new_streak,
            "last_focus_date": today.strftime("%Y-%m-%d")
        },
         "$inc": {"missions_completed": 1, "daily_focus_minutes": duration_minutes}}
    )
    
    return {
        "message": f"Task completed! +{xp_bonus} XP awarded.", 
        "xp": current_xp, 
        "level": new_level,
        "streak": new_streak
    }

# ── Standardized Alias Routes (Spec Compliance) ───────────────────────────────

@router.post("/start-task")
async def start_task_alias(payload: Dict[str, str], db = Depends(get_database), current_user: str = Depends(get_current_user)):
    task_id = payload.get("task_id")
    if not task_id:
        raise HTTPException(status_code=400, detail="task_id required")
    return await start_task(task_id, db, current_user)

@router.post("/complete-task")
async def complete_task_alias(payload: Dict[str, str], db = Depends(get_database), current_user: str = Depends(get_current_user)):
    task_id = payload.get("task_id")
    if not task_id:
        raise HTTPException(status_code=400, detail="task_id required")
    return await complete_task(task_id, db, current_user)

@router.post("/cancel-task")
async def cancel_task_alias(payload: Dict[str, str], db = Depends(get_database), current_user: str = Depends(get_current_user)):
    task_id = payload.get("task_id")
    if not task_id:
        raise HTTPException(status_code=400, detail="task_id required")
    return await cancel_task(task_id, db, current_user)

@router.post("/{task_id}/cancel")
async def cancel_task(task_id: str, db = Depends(get_database), current_user: str = Depends(get_current_user)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    task = await db["task_logs"].find_one({"id": task_id, "user_id": current_user})
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found for user {current_user}")
        
    if task.get("completed"):
        raise HTTPException(status_code=400, detail="Cannot abandon a completed task")
        
    result = await db["task_logs"].update_one(
        {"id": task_id, "user_id": current_user},
        {"$set": {"status": "pending"}, "$unset": {"start_time": ""}}
    )
        
    return {"message": "Task session abandoned."}


@router.get("/profile")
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
