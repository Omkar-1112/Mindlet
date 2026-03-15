from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    user_id: str
    onboarding_completed: bool = False
    
    # Profiling Fields
    role: Optional[str] = None
    goal: Optional[str] = None
    skills: Optional[List[str]] = None
    productive_time: Optional[str] = None
    focus_hours: Optional[str] = None
    distraction_apps: Optional[List[str]] = None
    phone_check_frequency: Optional[str] = None
    distraction_triggers: Optional[List[str]] = None
    task_preference: Optional[str] = None
    task_duration: Optional[str] = None
    motivation_style: Optional[str] = None
    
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
