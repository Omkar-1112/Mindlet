import asyncio
import os
import json
from database.mongodb import connect_to_mongo, close_mongo_connection, get_database
from llm.groq_client import generate_intervention

async def test_personalization():
    await connect_to_mongo()
    db = get_database()
    
    user_id = "test_onboarding_user"
    
    # 1. Seed user with onboarding data
    onboarding_data = {
        "user_id": user_id,
        "role": "Data Analyst",
        "goal": "Master SQL and Statistics",
        "skills": ["SQL", "Python", "Tableau"],
        "productive_time": "Morning",
        "focus_hours": "4-6 hours",
        "distraction_apps": ["Instagram", "Twitter"],
        "onboarding_completed": True,
        "task_preference": "Quick Quiz",
        "task_duration": "1-3 mins"
    }
    
    await db["users"].delete_many({"user_id": user_id})
    await db["users"].insert_one(onboarding_data)
    print(f"Seeded user {user_id} with onboarding data.")
    
    # 2. Simulate distraction context
    context = {
        "social_usage_last_5min": 4.5,
        "app_switch_rate": 12,
        "focus_trend": -1
    }
    
    # 3. Generate personalized intervention
    print("Generating personalized intervention...")
    intervention = await generate_intervention(context, onboarding_data)
    
    print("\n--- Generated Intervention ---")
    print(json.dumps(intervention, indent=2))
    print("------------------------------\n")
    
    # Check if personalization keywords are present (heuristic)
    question_lower = intervention.get("question", "").lower()
    personalization_keywords = ["sql", "python", "data", "analyst", "query", "table"]
    
    found_keywords = [kw for kw in personalization_keywords if kw in question_lower]
    
    if found_keywords:
        print(f"SUCCESS: Personalization detected! Keywords found: {found_keywords}")
    else:
        print("WARNING: No obvious personalization keywords found in the question. This might happen with LLM variance, but usually it should pick up on the context.")

    await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(test_personalization())
