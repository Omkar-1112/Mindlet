from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("MONGO_DB", "mindlet_db")

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

db_config = MongoDB()

async def connect_to_mongo():
    try:
        db_config.client = AsyncIOMotorClient(MONGO_URL)
        db_config.db = db_config.client[DATABASE_NAME]
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")

async def close_mongo_connection():
    if db_config.client is not None:
        db_config.client.close()

def get_database():
    return db_config.db
