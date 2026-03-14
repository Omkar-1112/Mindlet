import asyncio
from database.mongodb import connect_to_mongo, close_mongo_connection, db_config

async def test_connection():
    try:
        await connect_to_mongo()
        if db_config.db is not None:
             print("Successfully connected to MongoDB.")
             print("Available collections:")
             collections = await db_config.db.list_collection_names()
             print(collections)
        else:
             print("Failed to initialize database connection.")
    except Exception as e:
        print(f"Error connecting: {e}")
    finally:
        await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(test_connection())
