import asyncio
from datetime import datetime, timezone
from database.mongodb import connect_to_mongo, close_mongo_connection, db_config

async def insert_test_data():
    try:
        await connect_to_mongo()
        db = db_config.db
        
        if db is not None:
            print("Successfully connected. Inserting test data...")

            # 1. Insert Test User
            test_user = {
                "user_id": "user_test_123",
                "profile": "Student",
                "goal": "Study for midterms",
                "schedule": "09:00 - 17:00",
                "level": 1,
                "xp": 100,
                "streak": 3,
                "focus_score": 85.5
            }
            
            user_result = await db["users"].insert_one(test_user)
            print(f"Inserted User with ID: {user_result.inserted_id}")

            # 2. Insert Test Focus History (Feature Packet Simulation)
            test_focus_entry = {
                "user_id": "user_test_123",
                "timestamp": datetime.now(timezone.utc),
                "prediction": 0,  # 0 -> Productive
                "app_category": "Productivity",
                "session_duration": 1200 # 20 minutes
            }
            
            focus_result = await db["focus_history"].insert_one(test_focus_entry)
            print(f"Inserted Focus History with ID: {focus_result.inserted_id}")

            # 3. Insert Test Task Log
            test_task_log = {
                "task_id": "task_001",
                "user_id": "user_test_123",
                "task_text": "Read documentation for 20 minutes",
                "created_at": datetime.now(timezone.utc),
                "completed_at": None,
                "validation_status": "pending"
            }
            
            task_result = await db["task_logs"].insert_one(test_task_log)
            print(f"Inserted Task Log with ID: {task_result.inserted_id}")
            
            print("\nVerification: Reading back the user data...")
            fetched_user = await db["users"].find_one({"user_id": "user_test_123"})
            print(f"Fetched User: {fetched_user}")

        else:
            print("Failed to initialize database connection.")

    except Exception as e:
        print(f"Error inserting: {e}")
    finally:
        await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(insert_test_data())
