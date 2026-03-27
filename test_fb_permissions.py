import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("TOKEN MISSING")
else:
    # Use debug_token endpoint to check scopes
    # We need an app access token or a long-lived user token to check a page token's scopes usually,
    # but we can try the /me/permissions endpoint with the page token.
    url = f"https://graph.facebook.com/v19.0/me/permissions?access_token={token}"
    try:
        res = requests.get(url)
        print(f"Status: {res.status_code}")
        print(f"Full Response: {res.text}")
        if res.status_code != 200:
            data = res.json()
            error = data.get("error", {})
            print(f"Error Message: {error.get('message')}")
            print(f"Error Code: {error.get('code')}")
            print(f"Error Subcode: {error.get('error_subcode')}")
    except Exception as e:
        print(f"Error: {e}")
