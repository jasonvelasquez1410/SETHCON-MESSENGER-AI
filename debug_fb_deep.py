import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("TOKEN MISSING")
else:
    # 1. Page Details
    res1 = requests.get(f"https://graph.facebook.com/v19.0/me?fields=id,name,category,link&access_token={token}")
    print(f"Page Details: {res1.text}")
    
    # 2. Subscribed Apps
    res2 = requests.get(f"https://graph.facebook.com/v19.0/me/subscribed_apps?access_token={token}")
    print(f"Subscribed Apps: {res2.text}")
