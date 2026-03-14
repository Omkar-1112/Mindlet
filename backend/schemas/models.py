from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    user_id: str
    profile: Optional[str] = None
    goal: Optional[str] = None
    level: int = 1
    xp: int = 0
    streak: int = 0
    focus_score: float = 0.0
    missions_completed: int = 0
    distractions_avoided: int = 0

class UserCreate(UserBase):
    password: str

class UserInDB(UserBase):
    hashed_password: str

class TaskLog(BaseModel):
    task_id: str
    user_id: str
    task_text: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    validation_status: str

class FocusHistory(BaseModel):
    user_id: str
    timestamp: datetime
    prediction: int
    app_category: Optional[str] = None
    session_duration: float

class DistractionLog(BaseModel):
    user_id: str
    timestamp: datetime
    app_name: str
    intervention_triggered: bool
    intervention_completed: bool
