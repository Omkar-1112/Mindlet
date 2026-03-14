from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGODB_URL", os.getenv("MONGO_URL", "mongodb://localhost:27017"))
DATABASE_NAME = os.getenv("MONGO_DB", "mindlet_db")

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

db_config = MongoDB()

import urllib.parse

async def connect_to_mongo():
    try:
        # Check if URL needs escaping (rough heuristic for unescaped passwords with @)
        parsed_url = urllib.parse.urlparse(MONGO_URL)
        if parsed_url.password and '@' in parsed_url.password:
            safe_password = urllib.parse.quote_plus(parsed_url.password)
            netloc = parsed_url.netloc.replace(f":{parsed_url.password}@", f":{safe_password}@")
            safe_url = urllib.parse.urlunparse(parsed_url._replace(netloc=netloc))
            client_url = safe_url
        else:
            client_url = MONGO_URL
            
        db_config.client = AsyncIOMotorClient(client_url)
        db_config.db = db_config.client[DATABASE_NAME]
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")

async def close_mongo_connection():
    if db_config.client is not None:
        db_config.client.close()

def get_database():
    return db_config.db
