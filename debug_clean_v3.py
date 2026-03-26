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
    me_req = requests.get(f"https://graph.facebook.com/v19.0/me?access_token={token.strip()}")
    me = me_req.json()
    print(f"IDENTITY_NAME: {me.get('name')}")
    print(f"IDENTITY_ID: {me.get('id')}")

    convs_req = requests.get(f"https://graph.facebook.com/v19.0/me/conversations?access_token={token.strip()}&limit=10")
    print(f"CONVS_STATUS: {convs_req.status_code}")
    if convs_req.status_code != 200:
        print(f"CONVS_ERROR: {json.dumps(convs_req.json(), indent=2)}")
    else:
        print(f"CONVERSATION_COUNT: {len(convs_req.json().get('data', []))}")

    # Check the user's provided Page ID
    target_id = "100057078954858"
    target_req = requests.get(f"https://graph.facebook.com/v19.0/{target_id}?access_token={token.strip()}")
    print(f"TARGET_PAGE_STATUS: {target_req.status_code}")
    if target_req.status_code == 200:
        print(f"TARGET_PAGE_NAME: {target_req.json().get('name')}")
    else:
        print(f"TARGET_PAGE_ERROR: {target_req.json().get('error', {}).get('message')}")

except Exception as e:
    print(f"EXCEPTION: {str(e)}")
