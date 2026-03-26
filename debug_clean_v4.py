import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("TOKEN_NOT_FOUND")
    exit()

def debug_api(url, name):
    print(f"\n--- DEBUG: {name} ---")
    try:
        r = requests.get(url)
        print(f"STATUS: {r.status_code}")
        print(f"RESPONSE: {json.dumps(r.json(), indent=2)}")
    except Exception as e:
        print(f"EXCEPTION: {str(e)}")

debug_api(f"https://graph.facebook.com/v19.0/me?access_token={token.strip()}", "ME_IDENTITY")
debug_api(f"https://graph.facebook.com/v19.0/me/conversations?access_token={token.strip()}&limit=5", "CONVERSATIONS")
debug_api(f"https://graph.facebook.com/debug_token?input_token={token.strip()}&access_token={token.strip()}", "TOKEN_INFO")

# Check the user's Page ID
target_id = "100057078954858"
debug_api(f"https://graph.facebook.com/v19.0/{target_id}?access_token={token.strip()}&fields=name,id,tasks", "TARGET_PAGE")
