# create_test_bookmark.py
import asyncio
import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

async def create_test_bookmark():
    conn = await asyncpg.connect(os.getenv('DATABASE_URL'))
    
    try:
        # Get the first user ID
        # user = await conn.fetchrow("SELECT id FROM users LIMIT 1")
        user = "cmfs3rl870000zwkvhd2164b1"
        if not user:
            print("No users found! Create a user first.")
            return
        
        user_id = user
        print(f"Using user ID: {user}")
        
        # Create a test bookmark with pending status
        result = await conn.execute("""
            INSERT INTO bookmarks (url, title, status, user_id, created_at, updated_at)
            VALUES ($1, $2, $3, $4, NOW(), NOW())
            RETURNING id
        """, "https://example.com", "Example Domain", "pending", user)
        
        print(f"Created test bookmark: {result}")
        
        # Verify it was created
        bookmarks = await conn.fetch("SELECT * FROM bookmarks WHERE status = 'pending'")
        print(f"Pending bookmarks now: {len(bookmarks)}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(create_test_bookmark())