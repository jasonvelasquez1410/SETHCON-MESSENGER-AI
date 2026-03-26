import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("ERROR: FB_PAGE_ACCESS_TOKEN not found in .env")
    exit(1)

print(f"DEBUG: Token found (length: {len(token)})")

try:
    # 1. Check Identity
    me_res = requests.get(f"https://graph.facebook.com/v19.0/me?access_token={token}")
    me_data = me_res.json()
    print("\n--- IDENTITY (/me) ---")
    print(me_data)
    
    # 2. Check Permissions
    debug_res = requests.get(f"https://graph.facebook.com/debug_token?input_token={token}&access_token={token}")
    debug_data = debug_res.json()
    print("\n--- TOKEN DEBUG ---")
    print(debug_data)
    
    # 3. Check Conversations
    conv_res = requests.get(f"https://graph.facebook.com/v19.0/me/conversations?access_token={token}&limit=5")
    conv_data = conv_res.json()
    print("\n--- RECENT CONVERSATIONS ---")
    print(f"Count: {len(conv_data.get('data', []))}")
    if conv_data.get('data'):
        print("Latest Thread ID:", conv_data['data'][0]['id'])
    else:
        print("No conversations found in the top 5.")

except Exception as e:
    print(f"ERROR: {e}")
