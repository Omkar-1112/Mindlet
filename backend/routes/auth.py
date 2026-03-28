from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from schemas.models import UserCreate, UserInDB
from database.mongodb import get_database
from security import get_password_hash, verify_password, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from datetime import timedelta
from typing import Dict, Any

from routes.onboarding_data import BASE_QUESTIONS, ROLE_SPECIFIC_QUESTIONS
from llm.groq_client import generate_onboarding_questions
from utils.onboarding_helper import generate_user_context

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

@router.post("/generate-survey")
async def generate_survey(role_data: Dict[str, str], current_user: str = Depends(get_current_user)):
    role = role_data.get("role")
    if not role:
        raise HTTPException(status_code=400, detail="Role is required")
    
    questions = BASE_QUESTIONS.copy()
    
    if role in ROLE_SPECIFIC_QUESTIONS:
        questions.extend(ROLE_SPECIFIC_QUESTIONS[role])
    elif role == "Other" or role not in ROLE_SPECIFIC_QUESTIONS:
        # If it's "Other", they should have provided a custom role name in a follow up or we use 'Other'
        # The frontend might send { "role": "Other", "custom_role": "Baker" }
        custom_role = role_data.get("custom_role", role)
        dynamic_questions = await generate_onboarding_questions(custom_role)
        questions.extend(dynamic_questions)
        
    return {"questions": questions}

@router.post("/complete-onboarding")
async def complete_onboarding(onboarding_data: Dict[str, Any], current_user: str = Depends(get_current_user), db = Depends(get_database)):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not ready")
    
    # Save raw responses and generate context
    user_context = generate_user_context(onboarding_data)
    
    update_data = {
        "onboarding_responses": onboarding_data,
        "user_context": user_context,
        "onboarding_completed": True,
        "role": user_context["role"], # Ensure top level role is updated
        "goal": user_context["goal"]   # Ensure top level goal is updated
    }
    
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
