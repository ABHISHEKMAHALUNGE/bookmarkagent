# app/processor.py
import asyncio
import json
import os
from typing import Optional
from playwright.async_api import async_playwright
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_community.llms import OpenAI  # Fixed import
from dotenv import load_dotenv

load_dotenv()

class ContentProcessor:
    def __init__(self):
        self.llm = OpenAI(
            temperature=0, 
            openai_api_key=os.getenv('OPENAI_API_KEY'),
            max_retries=2
        )
        
        # Define prompt templates
        self.summary_prompt = PromptTemplate(
            input_variables=["content"],
            template="Please provide a concise summary of the following text, focusing on the key points and conclusions. Return only the summary, nothing else:\n\n{content}"
        )
        
        self.entities_prompt = PromptTemplate(
            input_variables=["content"],
            template="Extract the key entities (people, organizations, locations, and central concepts) from the following text. Return them as a JSON array of strings:\n\n{content}"
        )
        
        self.summary_chain = LLMChain(llm=self.llm, prompt=self.summary_prompt)
        self.entities_chain = LLMChain(llm=self.llm, prompt=self.entities_prompt)
    
    async def fetch_content(self, url: str) -> Optional[str]:
        """Fetch and clean webpage content using Playwright"""
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            
            try:
                await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                
                # Get page title
                title = await page.title()
                
                # Try to get main content
                content = await page.evaluate("""
                    () => {
                        // Try to find main content areas
                        const selectors = [
                            'article',
                            'main',
                            '[role="main"]',
                            '.content',
                            '.main-content',
                            '.post-content',
                            '.article-content'
                        ];
                        
                        for (const selector of selectors) {
                            const element = document.querySelector(selector);
                            if (element) return element.innerText;
                        }
                        
                        // Fallback to body
                        return document.body.innerText;
                    }
                """)
                
                await browser.close()
                return f"Title: {title}\n\nContent: {content}"
                
            except Exception as e:
                print(f"Error fetching {url}: {e}")
                await browser.close()
                return None
    
    async def process_content(self, content: str):
        """Process content with AI to generate summary and entities"""
        try:
            # Limit content length to avoid token limits
            truncated_content = content[:3000]
            
            # Generate summary
            summary = await self.summary_chain.arun(content=truncated_content)
            
            # Extract entities
            entities_result = await self.entities_chain.arun(content=truncated_content)
            
            # Try to parse JSON, fallback to simple list if invalid
            try:
                entities = json.loads(entities_result)
            except json.JSONDecodeError:
                # Simple fallback: split by lines or commas
                entities = []
                for line in entities_result.split('\n'):
                    if line.strip() and not line.strip().startswith(('{', '[', '"')):
                        entities.append(line.strip())
            
            return {
                'summary': summary.strip(),
                'entities': json.dumps(entities) if entities else '[]'
            }
            
        except Exception as e:
            print(f"Error processing content: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    async def process_bookmark(self, bookmark_url: str):
        """Full processing pipeline for a bookmark"""
        print(f"📖 Processing bookmark: {bookmark_url}")
        
        # Step 1: Fetch content
        content = await self.fetch_content(bookmark_url)
        if not content:
            print(f"❌ Failed to fetch content from: {bookmark_url}")
            return None
        
        # Step 2: Process with AI
        results = await self.process_content(content)
        if not results:
            print(f"❌ Failed to process content from: {bookmark_url}")
            return None
        
        return {
            'content': content[:1000] + "..." if len(content) > 1000 else content,  # Truncate for DB
            **results
        }