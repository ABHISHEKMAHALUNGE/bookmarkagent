# update_existing_bookmarks.py
import asyncio
import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

async def update_existing_bookmarks():
    conn = await asyncpg.connect(os.getenv('DATABASE_URL'))
    
    try:
        # Update all bookmarks without a status to 'pending'
        result = await conn.execute("""
            UPDATE bookmarks 
            SET status = 'pending' 
            WHERE status IS NULL OR status = ''
        """)
        
        print(f"Updated bookmarks: {result}")
        
        # Check how many pending bookmarks we have now
        pending = await conn.fetch("SELECT COUNT(*) FROM bookmarks WHERE status = 'pending'")
        print(f"Pending bookmarks: {pending[0]['count']}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(update_existing_bookmarks())