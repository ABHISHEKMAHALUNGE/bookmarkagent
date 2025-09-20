# app/main.py
import asyncio
import os
from dotenv import load_dotenv
from app.database import Database
from app.free_ai_processor import FreeAIProcessor  # Use free AI processor

load_dotenv()

class BookmarkWorker:
    def __init__(self):
        self.db = Database()
        self.processor = FreeAIProcessor()  # Use free AI processor
        self.check_interval = int(os.getenv('CHECK_INTERVAL', 30))
    
    async def process_pending_bookmarks(self):
        """Main processing loop"""
        await self.db.connect()
        
        try:
            while True:
                print("🔍 Checking for pending bookmarks...")
                
                # Get pending bookmarks
                bookmarks = await self.db.get_pending_bookmarks()
                print(f"📚 Found {len(bookmarks)} pending bookmarks")
                
                for bookmark in bookmarks:
                    try:
                        await self.db.update_bookmark_status(bookmark['id'], 'processing')
                        print(f"🔄 Processing: {bookmark['url']}")
                        
                        results = await self.processor.process_bookmark(bookmark['url'])
                        
                        if results:
                            await self.db.update_bookmark_content(
                                bookmark['id'],
                                results['content'],
                                results['summary'],
                                results['entities']
                            )
                            print(f"✅ Success: {bookmark['url']}")
                            print(f"   Summary: {results['summary'][:80]}...")
                        else:
                            await self.db.update_bookmark_status(bookmark['id'], 'failed')
                            print(f"❌ Failed: {bookmark['url']}")
                            
                    except Exception as e:
                        print(f"⚠️ Error: {e}")
                        await self.db.update_bookmark_status(bookmark['id'], 'failed')
                
                print(f"⏳ Waiting {self.check_interval} seconds...")
                await asyncio.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            print("🛑 Shutting down...")
        finally:
            await self.db.disconnect()

async def main():
    worker = BookmarkWorker()
    await worker.process_pending_bookmarks()

if __name__ == "__main__":
    asyncio.run(main())