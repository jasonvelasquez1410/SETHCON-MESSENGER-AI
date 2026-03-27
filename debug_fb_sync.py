import os
import requests
from dotenv import load_dotenv
import json
import sys

# Force UTF-8 for output
import sys
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

def debug_sync():
    with open("fb_debug_output.txt", "w", encoding="utf-8") as f:
        def log(msg):
            print(msg)
            f.write(msg + "\n")

        if not token:
            log("❌ TOKEN MISSING in .env")
            return

        log("--- 1. Testing /me ---")
        me_res = requests.get(f"https://graph.facebook.com/v19.0/me?access_token={token}")
        me_data = me_res.json()
        log(f"Me Response: {json.dumps(me_data, indent=2)}")
        my_id = me_data.get("id")
        
        log("\n--- 2. Testing Scopes/Permissions ---")
        permissions_res = requests.get(f"https://graph.facebook.com/v19.0/me/permissions?access_token={token}")
        log(f"Permissions: {json.dumps(permissions_res.json(), indent=2)}")

        log("\n--- 3. Testing Conversations (/me/conversations) ---")
        conv_url = "https://graph.facebook.com/v19.0/me/conversations"
        params = {"access_token": token, "limit": 10}
        conv_res = requests.get(conv_url, params=params)
        conv_data = conv_res.json()
        log(f"Conversations Count: {len(conv_data.get('data', []))}")
        if "error" in conv_data:
            log(f"❌ Conversations Error: {conv_data['error'].get('message')}")
        else:
            log(f"Successfully fetched {len(conv_data.get('data', []))} conversations.")

        log("\n--- 4. Testing Feed (/me/feed) ---")
        feed_url = "https://graph.facebook.com/v19.0/me/feed"
        feed_res = requests.get(f"{feed_url}?access_token={token}&limit=5")
        feed_data = feed_res.json()
        log(f"Feed Count: {len(feed_data.get('data', []))}")
        if "error" in feed_data:
            log(f"❌ Feed Error: {feed_data['error'].get('message')}")

if __name__ == "__main__":
    debug_sync()
