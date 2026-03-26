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
    me = requests.get(f"https://graph.facebook.com/v19.0/me?access_token={token}").json()
    print(f"IDENTITY_NAME: {me.get('name')}")
    print(f"IDENTITY_ID: {me.get('id')}")

    debug = requests.get(f"https://graph.facebook.com/debug_token?input_token={token}&access_token={token}").json()
    scopes = debug.get('data', {}).get('scopes', [])
    print(f"SCOPES: {', '.join(scopes)}")
    
    convs = requests.get(f"https://graph.facebook.com/v19.0/me/conversations?access_token={token}&limit=10").json()
    print(f"CONVERSATION_COUNT: {len(convs.get('data', []))}")
    if 'error' in convs:
        print(f"CONVERSATION_ERROR: {convs['error'].get('message')}")

except Exception as e:
    print(f"EXCEPTION: {str(e)}")
