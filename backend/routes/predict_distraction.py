from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from schemas.feature_packet import FeaturePacket, PredictionResponse
from ml_engine.predictor import get_predictor, DistractionPredictor
from llm.groq_client import generate_intervention
from database.mongodb import get_database
from security import get_current_user
from datetime import datetime

router = APIRouter()

async def save_prediction_and_intervention(db, packet: FeaturePacket, prediction: int, intervention: dict):
    # Save the window packet and prediction
    focus_record = {
        "user_id": packet.user_id,
        "timestamp": packet.timestamp,
        "prediction": prediction,
        "features": packet.model_dump()
    }
    await db["focus_history"].insert_one(focus_record)
    
    # If there was an intervention, log it
    if intervention:
        intervention_record = {
            "user_id": packet.user_id,
            "timestamp": datetime.utcnow(),
            "intervention": intervention,
            "status": "triggered"
        }
        await db["distraction_logs"].insert_one(intervention_record)

@router.post("/", response_model=PredictionResponse)
async def predict_distraction(packet: FeaturePacket, 
                              background_tasks: BackgroundTasks,
                              predictor: DistractionPredictor = Depends(get_predictor),
                              db = Depends(get_database),
                              current_user: str = Depends(get_current_user)):
    # Enhanced logging for debug
    print(f"DEBUG: Monitoring request from {current_user} at {packet.timestamp}")
    print(f"DEBUG: Social Usage: {packet.social_usage_last_5min}m, App Shifts: {packet.app_switch_rate}")
    
    # Ensure MongoDB is connected
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection failed")

    feature_vector = [
        packet.hour_of_day,
        packet.day_of_week,
        packet.social_usage_last_5min,
        packet.social_ratio,
        packet.app_switch_rate,
        packet.notification_spike,
        packet.unlock_count,
        packet.avg_session_last_5min,
        packet.focus_trend
    ]

    result = predictor.predict(feature_vector)
    prediction = result["prediction"]
    probability = result["probability"]
    
    intervention_data = None
    
    # If distracted, trigger intervention
    if prediction == 1 or probability > 0.6:
        # Fetch user profile for personalization
        user_profile = await db["users"].find_one({"user_id": current_user})
        intervention_data = await generate_intervention(packet.model_dump(), user_profile)
        
    # Run DB insert in background to avoid blocking response
    background_tasks.add_task(save_prediction_and_intervention, db, packet, prediction, intervention_data)
        
    return PredictionResponse(
        prediction=prediction,
        probability=probability,
        intervention=intervention_data
    )
