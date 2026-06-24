import asyncio
import os
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from playwright.async_api import async_playwright, Page

# Global page object for the agent tools to interact with
current_page: Page = None

@tool
async def navigate_to(url: str) -> str:
    """Navigate the browser to a specific URL."""
    try:
        if not url.startswith("http"):
            url = f"https://{url}"
        await current_page.goto(url)
        return f"Successfully navigated to {url}. Page title is '{await current_page.title()}'"
    except Exception as e:
        return f"Failed to navigate: {str(e)}"

@tool
async def click_element(selector: str) -> str:
    """Click an element on the current page using a CSS selector."""
    try:
        await current_page.click(selector, timeout=5000)
        return f"Clicked element matching '{selector}'"
    except Exception as e:
        return f"Failed to click element: {str(e)}"

@tool
async def type_text(selector: str, text: str) -> str:
    """Type text into an input field on the current page using a CSS selector."""
    try:
        await current_page.fill(selector, text, timeout=5000)
        return f"Typed '{text}' into '{selector}'"
    except Exception as e:
        return f"Failed to type text: {str(e)}"

async def main():
    global current_page
    
    # 1. Initialize Browser
    p = await async_playwright().start()
    browser = await p.chromium.launch(headless=False)
    current_page = await browser.new_page()

    # 2. Setup LangChain Agent using Gemini!
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
    tools = [navigate_to, click_element, type_text]
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a web automation agent. You control a browser using tools. "
                   "Always use the provided tools to complete user requests. "
                   "If searching Google, navigate to google.com, type in 'textarea[name=\"q\"]', and press Enter by appending \\n to the text or clicking the search button."),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    # 3. Memory Setup
    chat_history = InMemoryChatMessageHistory()

    try:
        # 4. Test Loop
        commands = [
            "Go to google.com",
            "Type 'AI news' into the search box (selector is textarea[name=\"q\"])",
            "Now click the Google Search button (selector is input[name=\"btnK\"])"
        ]
        
        for command in commands:
            print(f"\nUser Command: {command}")
            chat_history.add_user_message(command)
            
            result = await agent_executor.ainvoke({
                "input": command,
                "chat_history": chat_history.messages
            })
            
            chat_history.add_ai_message(result["output"])
            print(f"Agent Reply: {result['output']}")
            await asyncio.sleep(2) 
            
    finally:
        await browser.close()
        await p.stop()

if __name__ == "__main__":
    asyncio.run(main())