# app/database.py
import os
import asyncpg
from dotenv import load_dotenv
import json

load_dotenv()

class Database:
    def __init__(self):
        self.connection = None
        self.db_url = os.getenv('DATABASE_URL')
    
    async def connect(self):
        """Connect to the database"""
        self.connection = await asyncpg.connect(self.db_url)
    
    async def disconnect(self):
        """Disconnect from the database"""
        if self.connection:
            await self.connection.close()
    
    async def get_pending_bookmarks(self):
        """Get all bookmarks with status 'pending'"""
        query = """
            SELECT id, url, title, status, user_id 
            FROM bookmarks 
            WHERE status in ('pending', 'failed','processing') 
        """
        return await self.connection.fetch(query)
    
    async def update_bookmark_status(self, bookmark_id: str, status: str):
        """Update bookmark status"""
        query = """
            UPDATE bookmarks 
            SET status = $1, updated_at = NOW() 
            WHERE id = $2
        """
        await self.connection.execute(query, status, bookmark_id)
    
    async def update_bookmark_content(self, bookmark_id: str, content: str, summary: str, entities: str):
        """Update bookmark with processed content"""
        query = """
            UPDATE bookmarks 
            SET content = $1, summary = $2, entities = $3, 
                status = 'completed', updated_at = NOW() 
            WHERE id = $4
        """
        await self.connection.execute(query, content, summary, entities, bookmark_id)