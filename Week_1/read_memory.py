import asyncio
import json
import os

async def read_and_print_user_info(filepath: str):
    try:
        # Running standard file IO in a thread to keep it truly async-safe
        loop = asyncio.get_running_loop()
        with open(filepath, 'r') as file:
            data = await loop.run_in_executor(None, file.read)
            user_info = json.loads(data)
            
            print("--- User Memory ---")
            print(f"Name:    {user_info.get('name')}")
            print(f"Email:   {user_info.get('email')}")
            print(f"Phone:   {user_info.get('phone')}")
            print(f"Address: {user_info.get('address')}")
            print("-------------------")
            
    except FileNotFoundError:
        print(f"Error: Could not find the file at {filepath}")
    except json.JSONDecodeError:
        print("Error: The file is not valid JSON.")

if __name__ == "__main__":
    file_path = os.path.join(os.path.dirname(__file__), 'user_info.json')
    asyncio.run(read_and_print_user_info(file_path))