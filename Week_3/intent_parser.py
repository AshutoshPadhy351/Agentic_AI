import json
import os
import time
from google import genai
from google.genai import types

# Initialize the new Client
client = genai.Client()

SYSTEM_PROMPT = """
You are a browser automation intent parser. Convert natural language commands into a structured JSON payload.
The JSON must follow this exact schema:
{
  "action": "fill_form" | "navigate" | "email" | "summarize" | "click",
  "target_url": "url if applicable or null",
  "data": { "key-value pairs of extracted data" },
  "steps": [ "array of logical steps to accomplish the task" ]
}

Few-Shot Examples:
User: "Go to github.com and sign in"
JSON: {"action": "navigate", "target_url": "https://github.com", "data": {}, "steps": ["Open github.com", "Click sign in button"]}

User: "Apply to this job with my resume"
JSON: {"action": "fill_form", "target_url": null, "data": {"resume": "attached"}, "steps": ["Locate job application form", "Upload resume", "Submit form"]}

User: "Email this article summary to my boss"
JSON: {"action": "email", "target_url": null, "data": {"recipient": "boss", "content": "article summary"}, "steps": ["Open email client", "Draft summary", "Send to boss"]}
"""

def parse_intent(user_command: str) -> dict:
    try:
        # 1. Using the active gemini-2.5-flash model to avoid the 404
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=user_command,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json"
            )
        )
        return json.loads(response.text)
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    test_commands = [
        "apply to this job",
        "close all tabs",
        "email this summary to my boss",
        "go to wikipedia and search for Agentic AI",
        "fill out the contact form with my name Alex",
        "summarize the contents of this news page",
        "click the subscribe button at the bottom",
        "navigate to hackernews and read the top story",
        "send an email to john@test.com saying hello",
        "find the login form and enter my credentials"
    ]
    
    for idx, cmd in enumerate(test_commands, 1):
        print(f"\n--- Test {idx}: '{cmd}' ---")
        result = parse_intent(cmd)
        print(json.dumps(result, indent=2))
        
        # 2. Foolproof 15-second delay to safely clear the 5 requests/minute hurdle
        if idx < len(test_commands):
            print("...Waiting 15 seconds to satisfy strict free-tier rate limits...")
            time.sleep(15)