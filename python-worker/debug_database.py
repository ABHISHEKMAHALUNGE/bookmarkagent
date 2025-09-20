# debug_database.py
import asyncio
import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

async def debug_database():
    conn = await asyncpg.connect(os.getenv('DATABASE_URL'))
    
    try:
        # Check all bookmarks
        bookmarks = await conn.fetch("SELECT * FROM bookmarks")
        print(f"Total bookmarks: {len(bookmarks)}")
        
        for bookmark in bookmarks:
            print(f"ID: {bookmark['id']}")
            print(f"URL: {bookmark['url']}")
            print(f"Status: {bookmark['status']}")
            print(f"Title: {bookmark['title']}")
            print(f"User ID: {bookmark['user_id']}")
            print("---")
        
        # Check users table too
        users = await conn.fetch("SELECT * FROM users")
        print(f"Total users: {len(users)}")
        for user in users:
            print(f"User: {user['email']} (ID: {user['id']})")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(debug_database())