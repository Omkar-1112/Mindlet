from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from schemas.models import UserCreate, UserInDB
from database.mongodb import get_database
from security import get_password_hash, verify_password, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from datetime import timedelta
from typing import Dict, Any

router = APIRouter()

@router.post("/register", response_model=dict)
async def register(user_data: UserCreate, db=Depends(get_database)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    existing_user = await db["users"].find_one({"user_id": user_data.user_id})
    if existing_user:
        raise HTTPException(status_code=400, detail="Username/UserID already registered")
        
    hashed_password = get_password_hash(user_data.password)
    user_dict = user_data.model_dump()
    del user_dict["password"]
    user_dict["hashed_password"] = hashed_password
    
    await db["users"].insert_one(user_dict)
    return {"message": "User successfully registered"}

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db=Depends(get_database)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
        
    user = await db["users"].find_one({"user_id": form_data.username})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["user_id"]}, expires_delta=access_token_expires
    )
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "onboarding_completed": user.get("onboarding_completed", False)
    }

@router.post("/complete-onboarding")
async def complete_onboarding(onboarding_data: Dict[str, Any], current_user: str = Depends(get_current_user), db = Depends(get_database)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
    
    # Filter only the profiling fields
    profiling_fields = [
        "role", "goal", "skills", "productive_time", "focus_hours",
        "distraction_apps", "phone_check_frequency", "distraction_triggers",
        "task_preference", "task_duration", "motivation_style"
    ]
    
    update_data = {k: v for k, v in onboarding_data.items() if k in profiling_fields}
    update_data["onboarding_completed"] = True
    
    result = await db["users"].update_one(
        {"user_id": current_user},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        # Check if user exists but data didn't change
        user = await db["users"].find_one({"user_id": current_user})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
            
    return {"message": "Onboarding completed successfully"}
