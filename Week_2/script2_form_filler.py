import asyncio
import json
from playwright.async_api import async_playwright, TimeoutError

async def run_form_filler():
    with open('form_data.json', 'r') as f:
        data = json.load(f)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        try:
            print("Navigating to form...")
            await page.goto("https://demoqa.com/automation-practice-form", timeout=30000)
            
            print("Filling form fields...")
            await page.fill('#firstName', data['firstName'], timeout=5000)
            await page.fill('#lastName', data['lastName'])
            await page.fill('#userEmail', data['userEmail'])
            await page.click('label[for="gender-radio-2"]') # Female
            await page.fill('#userNumber', data['userNumber'])
            await page.fill('#currentAddress', data['currentAddress'])
            
            print("Taking screenshot...")
            await page.screenshot(path="form_filled.png", full_page=True)
            print("Screenshot saved as form_filled.png")
            
        except TimeoutError:
            print("Error: Element not found or page load timeout.")
        except Exception as e:
            print(f"Error interacting with the form: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run_form_filler())