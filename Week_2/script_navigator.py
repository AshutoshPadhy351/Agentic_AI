import asyncio
import json
from playwright.async_api import async_playwright, TimeoutError

async def run_navigator():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        try:
            print("Navigating to Hacker News...")
            await page.goto("https://news.ycombinator.com/", timeout=15000)
            
            # Extract top 5 titles
            elements = await page.query_selector_all('.titleline > a')
            top_articles = []
            
            for i in range(min(5, len(elements))):
                title = await elements[i].inner_text()
                link = await elements[i].get_attribute('href')
                top_articles.append({"title": title, "url": link})
            
            with open("top_5_articles.json", "w") as f:
                json.dump(top_articles, f, indent=4)
            print("Successfully saved top 5 articles to top_5_articles.json")
            
        except TimeoutError:
            print("Error: The page took too long to load.")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run_navigator())