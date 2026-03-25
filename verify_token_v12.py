import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("FB_PAGE_ACCESS_TOKEN")
page_id = "100057078954858"

print(f"Checking Token for Page ID: {page_id}")

url = f"https://graph.facebook.com/v19.0/{page_id}?fields=name,id,access_token&access_token={token}"
res = requests.get(url)
print(f"Response: {res.status_code}")
print(res.text)

if res.status_code == 200:
    print("SUCCESS: Token can access this Page!")
else:
    print("FAILURE: Token might not have access to this Page ID.")
