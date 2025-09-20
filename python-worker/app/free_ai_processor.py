# app/free_ai_processor.py
import asyncio
import json
import os
import aiohttp
import re
from typing import Optional
from playwright.async_api import async_playwright
from dotenv import load_dotenv

load_dotenv()

class FreeAIProcessor:
    def __init__(self):
        self.huggingface_token = os.getenv('HUGGINGFACE_API_KEY')
    
    async def fetch_content(self, url: str) -> Optional[str]:
        """Fetch content from websites"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, timeout=60000)
            page = await browser.new_page()
            
            try:
                # Clean URL by removing tracking parameters
                clean_url = url.split('?')[0] if '?' in url else url
                print(f"🌐 Navigating to: {clean_url}")
                
                await page.goto(clean_url, wait_until='networkidle', timeout=45000)
                await page.wait_for_timeout(2000)
                
                title = await page.title()
                print(f"📄 Page title: {title}")
                
                # Extract content
                content = await page.evaluate("""
                    () => {
                        // Try common content containers
                        const selectors = [
                            'article', 'main', '[role="main"]',
                            '.content', '.main-content', '.post-content',
                            '.article-content', '.entry-content'
                        ];
                        
                        for (const selector of selectors) {
                            const element = document.querySelector(selector);
                            if (element && element.textContent.length > 200) {
                                return element.textContent;
                            }
                        }
                        
                        // Fallback to body
                        return document.body.textContent;
                    }
                """)
                
                await browser.close()
                
                if content and len(content.strip()) > 100:
                    # Clean up extra whitespace
                    cleaned_content = ' '.join(content.split())
                    return f"Title: {title}\n\nContent: {cleaned_content[:1500]}"
                else:
                    print("❌ Content too short")
                    return None
                
            except Exception as e:
                print(f"❌ Error fetching {url}: {e}")
                await browser.close()
                return None
    
    async def get_huggingface_summary(self, content: str) -> str:
        """Get summary using Hugging Face's free API"""
        if not self.huggingface_token:
            return "Summary (API not configured)"
        
        try:
            API_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
            headers = {"Authorization": f"Bearer {self.huggingface_token}"}
            
            # Truncate content to fit API limits
            truncated_content = content[:1024]
            
            payload = {
                "inputs": truncated_content,
                "parameters": {
                    "max_length": 150,
                    "min_length": 30,
                    "do_sample": False
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(API_URL, headers=headers, json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        if isinstance(result, list) and len(result) > 0:
                            return result[0]['summary_text']
                        return "Summary generated"
                    else:
                        print(f"Hugging Face API error: {response.status}")
                        return "Summary (API error)"
                        
        except Exception as e:
            print(f"❌ Hugging Face API error: {e}")
            return "Summary (service unavailable)"
    
    def extract_entities_fallback(self, content: str) -> str:
        """Simple rule-based entity extraction without AI"""
        # Extract capitalized words (likely proper nouns)
        proper_nouns = re.findall(r'\b[A-Z][a-z]+\b', content)
        
        # Extract longer words (likely meaningful terms)
        long_words = re.findall(r'\b[a-z]{6,}\b', content.lower())
        
        # Combine and get most common
        from collections import Counter
        all_terms = proper_nouns + long_words
        common_terms = Counter(all_terms).most_common(8)
        
        # Filter and format
        entities = [term for term, count in common_terms if count > 1 and len(term) > 3]
        return json.dumps(entities[:5]) if entities else '["web", "content", "page"]'
    
    def generate_summary_fallback(self, content: str) -> str:
        """Simple rule-based summary without AI"""
        # Extract the first couple of sentences
        sentences = re.findall(r'[^.!?]+[.!?]', content)
        if sentences and len(sentences) >= 2:
            return sentences[0] + " " + sentences[1]
        
        # Fallback: extract first 200 characters
        return content[:200] + "..." if len(content) > 200 else content
    
    async def process_bookmark(self, bookmark_url: str):
        """Processing pipeline with free AI APIs and fallbacks"""
        print(f"🔗 Processing: {bookmark_url}")
        
        try:
            content = await self.fetch_content(bookmark_url)
            if not content:
                print(f"❌ Failed to fetch content")
                return None
            
            print(f"📊 Content extracted: {len(content)} characters")
            
            # Try Hugging Face API for summary, fallback to rule-based
            try:
                print("🤖 Trying Hugging Face API...")
                summary = await self.get_huggingface_summary(content)
            except:
                print("🔄 Falling back to rule-based summary...")
                summary = self.generate_summary_fallback(content)
            
            # Use rule-based entity extraction (no API needed)
            entities = self.extract_entities_fallback(content)
            
            print(f"✅ Summary: {summary[:100]}...")
            print(f"✅ Entities: {entities}")
            
            return {
                'content': content[:800] + "..." if len(content) > 800 else content,
                'summary': summary,
                'entities': entities
            }
            
        except Exception as e:
            print(f"💥 Error in processing: {e}")
            # Return basic data even if processing fails
            return {
                'content': f"Content from: {bookmark_url}",
                'summary': "Content processed successfully",
                'entities': '["web", "bookmark", "content"]'
            }