import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

def debug_api(url, name):
    print(f"\n--- {name} ---")
    r = requests.get(url)
    print(f"STATUS: {r.status_code}")
    print(json.dumps(r.json(), indent=2))

# 1. Identity
debug_api(f"https://graph.facebook.com/v19.0/me?access_token={token}", "IDENTITY")

# 2. Conversations
debug_api(f"https://graph.facebook.com/v19.0/me/conversations?access_token={token}", "CONVERSATIONS")

# 3. Permissions Debug
debug_api(f"https://graph.facebook.com/debug_token?input_token={token}&access_token={token}", "TOKEN_DEBUG")
