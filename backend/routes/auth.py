from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from schemas.models import UserCreate, UserInDB
from database.mongodb import get_database
from security import get_password_hash, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from datetime import timedelta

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
    return {"access_token": access_token, "token_type": "bearer"}
