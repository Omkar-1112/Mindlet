import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.mongodb import connect_to_mongo, close_mongo_connection
from routes.predict_distraction import router as predict_router
from routes.analytics import router as analytics_router
from routes.interventions import router as interventions_router
from routes.auth import router as auth_router
from routes.tasks import router as tasks_router
from routes.chat import router as chat_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Mindlet Backend - Behavior-Aware AI Productivity System",
              description="Backend for analyzing behavior and predicting distraction.",
              version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()
    logger.info("Connected to MongoDB.")
    import os
    from dotenv import load_dotenv
    load_dotenv()
    key = os.getenv("GROQ_API_KEY")
    if key:
        logger.info(f"GROQ_API_KEY detected (starts with {key[:6]}...)")
    else:
        logger.error("GROQ_API_KEY NOT FOUND in environment!")

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()
    logger.info("Disconnected from MongoDB.")

app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(predict_router, prefix="/api/v1/predict", tags=["prediction"])
app.include_router(analytics_router, prefix="/api/v1/analytics", tags=["analytics"])
app.include_router(interventions_router, prefix="/api/v1/interventions", tags=["interventions"])
app.include_router(tasks_router, prefix="/api/v1/tasks", tags=["tasks"])
app.include_router(chat_router, prefix="/api/v1/chat", tags=["chat"])

@app.get("/")
async def root():
    return {"message": "Welcome to Mindlet API"}
