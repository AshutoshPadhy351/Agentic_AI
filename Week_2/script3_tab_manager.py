import asyncio
from playwright.async_api import async_playwright

async def run_tab_manager():
    urls = [
        "https://example.com",
        "https://httpbin.org",
        "https://news.ycombinator.com",
        "https://www.wikipedia.org",
        "https://github.com"
    ]

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        
        try:
            print("Opening 5 tabs in parallel...")
            # Create 5 pages concurrently
            pages = [await context.new_page() for _ in range(5)]
            
            # Navigate concurrently
            await asyncio.gather(*(page.goto(url) for page, url in zip(pages, urls)))
            
            # Extract titles
            for i, page in enumerate(pages):
                title = await page.title()
                print(f"Tab {i+1} Title: {title}")
                
            print("Closing all tabs except the first...")
            # Close pages 1 through 4, keeping page 0 open
            for page in pages[1:]:
                await page.close()
                
            print("First tab remains open. Waiting 3 seconds before ending script...")
            await asyncio.sleep(3)
            
        except Exception as e:
            print(f"An error occurred during tab management: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run_tab_manager())