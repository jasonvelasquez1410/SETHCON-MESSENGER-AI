import asyncio
import os
import json
from dotenv import load_dotenv

# Mock app requirements
os.environ["GEMINI_API_KEY"] = "fake"
load_dotenv()

from api.index import get_admin_conversations

async def test():
    print("Testing get_admin_conversations direct...")
    result = await get_admin_conversations()
    threads = result.get("threads", [])
    errors = result.get("errors", [])
    
    print(f"Total Threads: {len(threads)}")
    print(f"Errors: {errors}")
    
    for t in threads:
        print(f"[{t['type'].upper()}] {t['customer_name']}: {t['last_message'][:50]}")

if __name__ == "__main__":
    asyncio.run(test())
