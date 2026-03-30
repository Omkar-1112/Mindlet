
import asyncio
import os
import sys

# Add the current directory to sys.path
sys.path.append(os.getcwd())

from database.mongodb import get_database

async def main():
    db = await get_database()
    if db is None:
        print("Could not connect to DB")
        return
        
    tasks = await db["task_logs"].find({}).to_list(length=100)
    print(f"Total tasks in DB: {len(tasks)}")
    for t in tasks:
        print(f"TITLE: {t.get('title')} | ID: {t.get('id')} | _ID: {str(t.get('_id'))} | STATUS: {t.get('status')} | USER: {t.get('user_id')}")

if __name__ == "__main__":
    asyncio.run(main())
