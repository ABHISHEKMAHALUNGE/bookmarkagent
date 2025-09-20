# app/local_processor.py
import asyncio
import json
import os
from typing import Optional
from playwright.async_api import async_playwright
import ollama
from dotenv import load_dotenv

load_dotenv()

class LocalContentProcessor:
    def __init__(self):
        self.model_name = "llama2"  # or "phi" for faster but less capable
    
    async def fetch_content(self, url: str) -> Optional[str]:
        """Fetch content from websites"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, timeout=60000)
            page = await browser.new_page()
            
            try:
                print(f"🌐 Navigating to: {url}")
                await page.goto(url, wait_until='networkidle', timeout=45000)
                await page.wait_for_timeout(3000)
                
                title = await page.title()
                print(f"📄 Page title: {title}")
                
                # Extract content
                content = await page.evaluate("""
                    () => {
                        const selectors = [
                            'article', 'main', '[role="main"]', 
                            '.content', '.main-content', '.post-content'
                        ];
                        
                        for (const selector of selectors) {
                            const element = document.querySelector(selector);
                            if (element && element.innerText.length > 100) {
                                return element.innerText;
                            }
                        }
                        
                        return document.body.innerText;
                    }
                """)
                
                await browser.close()
                
                if content and len(content.strip()) > 50:
                    return f"Title: {title}\n\nContent: {content}"
                else:
                    print("❌ Failed to extract meaningful content")
                    return None
                
            except Exception as e:
                print(f"❌ Error fetching {url}: {e}")
                await browser.close()
                return None
    
    async def get_ai_summary(self, content: str) -> str:
        """Get summary using local Ollama model"""
        try:
            truncated_content = content[:1500]  # Limit content length
            
            prompt = f"""
            Please provide a concise summary of the following web content. 
            Focus on the main points and key information. Be brief but informative.
            
            Content:
            {truncated_content}
            
            Summary:
            """
            
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    'temperature': 0.3,
                    'num_predict': 150  # Limit response length
                }
            )
            
            return response['response'].strip()
            
        except Exception as e:
            print(f"❌ Error getting local summary: {e}")
            return "Summary unavailable (local AI error)"
    
    async def get_ai_entities(self, content: str) -> str:
        """Get entities using local Ollama model"""
        try:
            truncated_content = content[:1200]
            
            prompt = f"""
            Extract the key entities (topics, concepts, technologies, products) 
            from the following text. Return ONLY a JSON array of strings, nothing else.
            
            Example: ["cloud computing", "containers", "AWS", "Kubernetes"]
            
            Text:
            {truncated_content}
            
            JSON array:
            """
            
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    'temperature': 0.1,
                    'num_predict': 100
                }
            )
            
            # Try to extract JSON array from response
            response_text = response['response'].strip()
            
            # Look for JSON array in the response
            import re
            json_match = re.search(r'\[.*\]', response_text)
            if json_match:
                try:
                    entities = json.loads(json_match.group())
                    return json.dumps(entities)
                except:
                    pass
            
            # Fallback: simple comma-separated list
            entities = [e.strip() for e in response_text.split(',') if e.strip()]
            return json.dumps(entities[:8])  # Limit to 8 entities
            
        except Exception as e:
            print(f"❌ Error getting local entities: {e}")
            return "[]"
    
    async def process_bookmark(self, bookmark_url: str):
        """Full processing pipeline for a bookmark"""
        print(f"🔗 Processing: {bookmark_url}")
        
        try:
            content = await self.fetch_content(bookmark_url)
            if not content:
                print(f"❌ Failed to fetch content from: {bookmark_url}")
                return None
            
            print(f"📊 Content length: {len(content)} characters")
            
            # Get AI results using local model
            print("🤖 Generating local AI summary...")
            summary = await self.get_ai_summary(content)
            
            print("🏷️  Extracting entities with local AI...")
            entities = await self.get_ai_entities(content)
            
            return {
                'content': content[:800] + "..." if len(content) > 800 else content,
                'summary': summary,
                'entities': entities
            }
            
        except Exception as e:
            print(f"💥 Error in processing pipeline: {e}")
            import traceback
            traceback.print_exc()
            return None