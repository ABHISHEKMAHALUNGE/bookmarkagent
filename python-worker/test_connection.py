# test_connection.py
import asyncio
import os
from app.database import Database

async def test_connection():
    db = Database()
    try:
        await db.connect()
        print("✅ Database connection successful!")
        
        # Test query
        bookmarks = await db.get_pending_bookmarks()
        print(f"📚 Found {len(bookmarks)} pending bookmarks")
        
        for bookmark in bookmarks:
            print(f"  - {bookmark['url']} (ID: {bookmark['id']})")
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await db.disconnect()

if __name__ == "__main__":
    asyncio.run(test_connection())