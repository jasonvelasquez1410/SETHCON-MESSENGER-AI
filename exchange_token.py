import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
user_token = os.getenv("FB_PAGE_ACCESS_TOKEN") # Currently has the User Token

def get_page_token(u_token, target_id="111141923698627"):
    url = f"https://graph.facebook.com/v19.0/me/accounts?access_token={u_token}"
    r = requests.get(url).json()
    if 'data' in r:
        for page in r['data']:
            if page['id'] == target_id:
                return page['access_token'], page['name']
    return None, None

page_token, page_name = get_page_token(user_token)

if page_token:
    print(f"SUCCESS: Found Page Token for {page_name}")
    print(f"PAGE_TOKEN: {page_token}")
    
    # Verify it works for conversations
    c_url = f"https://graph.facebook.com/v19.0/me/conversations?access_token={page_token}&limit=1"
    c_res = requests.get(c_url).json()
    if 'data' in c_res:
        print(f"VERIFIED: Can read conversations! Count: {len(c_res['data'])}")
    else:
        print(f"STILL_FAILED: {json.dumps(c_res, indent=2)}")
else:
    print("FAILED: Could not find target Page ID in your accounts list.")
