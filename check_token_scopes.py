import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("TOKEN MISSING")
else:
    url = "https://graph.facebook.com/v19.0/me/feed"
    params = {"access_token": token, "limit": 10, "fields": "message,created_time,id"}
    try:
        res = requests.get(url)
        print(f"Status: {res.status_code}")
        print(f"Response: {res.text}")
    except Exception as e:
        print(f"Error: {e}")
