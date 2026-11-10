lazy from playwright.async_api import async_playwright
lazy import markdownify
import asyncio
import logging
from ddgs import DDGS

class SearchEngine:
    def __init__(self):
        pass

    async def search(self, query, num_results=10):
        def run_search():
            with DDGS() as ddgs:
                results = ddgs.text(query, max_results=num_results)
                return [(result['title'], result['href'], result['body']) for result in results]

        try:
            return await asyncio.to_thread(run_search)
        except Exception as e:
            return None
    
    async def visit_url(self, url):
        try: 
            html_content = None
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                try:
                    context = await browser.new_context()
                    page = await context.new_page()
                    response = await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    if response and response.status >= 400:
                        raise RuntimeError(f"HTTP {response.status} for {url}")
                    html_content = await page.content()
                finally:
                    await browser.close()

            if html_content:
                markdown_text = markdownify.markdownify(html_content, heading_style="ATX")
                return markdown_text
            else:
                return None
        except Exception as e:
            None
                
search_engine = SearchEngine()
