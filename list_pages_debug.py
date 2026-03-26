import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("TOKEN_NOT_FOUND")
    exit()

try:
    # 1. Check Identity
    r_id = requests.get(f"https://graph.facebook.com/v19.0/me?access_token={token.strip()}").json()
    print(f"IDENTITY: {r_id.get('name')} ({r_id.get('id')})")

    # 2. List Pages
    r_pages = requests.get(f"https://graph.facebook.com/v19.0/me/accounts?access_token={token.strip()}").json()
    if 'data' in r_pages:
        print("\n--- PAGES VISIBLE TO THIS TOKEN ---")
        for p in r_pages['data']:
            print(f"- {p.get('name')} (ID: {p.get('id')})")
    else:
        print("\n--- NO ACCOUNTS/PAGES VISIBLE (TOKEN MAY BE PAGE-SPECIFIC) ---")

except Exception as e:
    print(f"EXCEPTION: {str(e)}")
