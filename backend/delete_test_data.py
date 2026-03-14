import asyncio
from database.mongodb import connect_to_mongo, close_mongo_connection, db_config

async def delete_test_data():
    try:
        await connect_to_mongo()
        db = db_config.db
        
        if db is not None:
            print("Successfully connected. Deleting test data...")

            # 1. Delete Test User
            user_res = await db["users"].delete_many({"user_id": "user_test_123"})
            print(f"Deleted {user_res.deleted_count} record(s) from 'users' collection.")

            # 2. Delete Test Focus History
            focus_res = await db["focus_history"].delete_many({"user_id": "user_test_123"})
            print(f"Deleted {focus_res.deleted_count} record(s) from 'focus_history' collection.")

            # 3. Delete Test Task Log
            task_res = await db["task_logs"].delete_many({"user_id": "user_test_123"})
            print(f"Deleted {task_res.deleted_count} record(s) from 'task_logs' collection.")

        else:
            print("Failed to initialize database connection.")

    except Exception as e:
        print(f"Error during deletion: {e}")
    finally:
        await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(delete_test_data())
