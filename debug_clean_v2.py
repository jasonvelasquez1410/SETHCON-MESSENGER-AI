import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("TOKEN_NOT_FOUND")
    exit()

print(f"DEBUG_TOKEN_LENGTH: {len(token.strip())}")

try:
    me_req = requests.get(f"https://graph.facebook.com/v19.0/me?access_token={token.strip()}")
    print(f"ME_STATUS: {me_req.status_code}")
    me = me_req.json()
    print(f"IDENTITY_NAME: {me.get('name')}")
    print(f"IDENTITY_ID: {me.get('id')}")

    debug_req = requests.get(f"https://graph.facebook.com/debug_token?input_token={token.strip()}&access_token={token.strip()}")
    print(f"DEBUG_STATUS: {debug_req.status_code}")
    debug = debug_req.json()
    if 'data' in debug:
        scopes = debug.get('data', {}).get('scopes', [])
        print(f"SCOPES: {', '.join(scopes)}")
        print(f"IS_VALID: {debug['data'].get('is_valid')}")
    else:
        print(f"DEBUG_ERROR: {debug.get('error', {}).get('message')}")
    
    convs_req = requests.get(f"https://graph.facebook.com/v19.0/me/conversations?access_token={token.strip()}&limit=10")
    print(f"CONVS_STATUS: {convs_req.status_code}")
    convs = convs_req.json()
    print(f"CONVERSATION_COUNT: {len(convs.get('data', []))}")

except Exception as e:
    print(f"EXCEPTION: {str(e)}")
