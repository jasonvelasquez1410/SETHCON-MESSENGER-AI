import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("FB_PAGE_ACCESS_TOKEN")

print("Fetching recent conversations for Sethcon Business Page...")

url = "https://graph.facebook.com/v19.0/me/conversations"
params = {"access_token": token, "limit": 5, "fields": "participants,updated_time,unread_count"}
res = requests.get(url, params=params)
print(f"Status: {res.status_code}")
data = res.json()

if "data" in data:
    print(f"SUCCESS: Found {len(data['data'])} active conversation threads!")
    for thread in data["data"]:
        names = [p["name"] for p in thread.get("participants", {}).get("data", [])]
        print(f"- Thread {thread['id']} with {', '.join(names)}")
else:
    print(f"ERROR: {data.get('error', {}).get('message', 'No data or unauthorized')}")
