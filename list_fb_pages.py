import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("FB_PAGE_ACCESS_TOKEN")

print("Fetching all accounts (Pages) accessible by this token...")

url = f"https://graph.facebook.com/v19.0/me/accounts?access_token={token}"
res = requests.get(url)
print(f"Response: {res.status_code}")
data = res.json()

if "data" in data:
    for page in data["data"]:
        print(f"--- PAGE FOUND ---")
        print(f"Name: {page.get('name')}")
        print(f"ID: {page.get('id')}")
        print(f"Permissions: {page.get('tasks')}")
else:
    print(f"ERROR: {data.get('error', {}).get('message', 'Unknown Error')}")
