from fastapi import APIRouter, Depends, HTTPException
from database.mongodb import get_database
from security import get_current_user
from llm.groq_client import chat_with_coach
from typing import Dict, Any
from datetime import datetime

router = APIRouter()

@router.post("/coach")
async def chat_with_ai_coach(
    payload: Dict[str, str],
    db = Depends(get_database),
    current_user: str = Depends(get_current_user)
):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    message = payload.get("message")
    if not message:
        raise HTTPException(status_code=400, detail="Message is required")
        
    user_data = await db["users"].find_one({"user_id": current_user})
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Build user profile context from onboarding data
    user_profile = {
        "role": user_data.get("role", "Professional"),
        "goal": user_data.get("goal", "Improve Focus"),
        "xp": user_data.get("xp", 0),
        "level": user_data.get("level", 1),
    }
    
    # Enrich context with today's actual task activity
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    task_cursor = db["task_logs"].find({
        "user_id": current_user,
        "created_at": {"$gte": today_start}
    })
    today_tasks = await task_cursor.to_list(length=20)
    
    completed = [t for t in today_tasks if t.get("completed")]
    pending   = [t for t in today_tasks if not t.get("completed")]
    
    if today_tasks:
        completed_titles = ", ".join(t.get("title", "Task") for t in completed) or "None yet"
        pending_titles   = ", ".join(t.get("title", "Task") for t in pending)   or "All done!"
        recent_history = (
            f"Today's tasks: {len(today_tasks)} total. "
            f"Completed ({len(completed)}): {completed_titles}. "
            f"Still pending ({len(pending)}): {pending_titles}. "
            f"User XP: {user_profile['xp']}, Level: {user_profile['level']}."
        )
    else:
        recent_history = (
            f"No tasks generated yet today. "
            f"User XP: {user_profile['xp']}, Level: {user_profile['level']}. "
            "The user may be just starting their day."
        )
    
    context = {
        "user_profile": user_profile,
        "recent_history": recent_history
    }
    
    # Call the LLM coach — powered by Groq/LLaMA
    response_text = await chat_with_coach(message, context)
    
    return {"reply": response_text}
