import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("TOKEN MISSING")
else:
    url = f"https://graph.facebook.com/v19.0/me?access_token={token}&fields=id,name"
    try:
        res = requests.get(url)
        print(f"Status: {res.status_code}")
        print(f"Response: {res.text}")
    except Exception as e:
        print(f"Error: {e}")
