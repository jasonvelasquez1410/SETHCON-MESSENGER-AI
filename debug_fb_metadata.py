import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("FB_PAGE_ACCESS_TOKEN")

print("Debugging Token Metadata...")

# Check basic 'me' endpoint
url = f"https://graph.facebook.com/v19.0/me?access_token={token}&fields=name,id"
res = requests.get(url)
print(f"Me Endpoint Status: {res.status_code}")
print(f"Me Data: {res.text}")

# Check App Metadata if it's a User Token
# (Note: Requires App Secret or just trying 'me/accounts')
print("\nChecking Permissions (me/permissions)...")
perm_url = f"https://graph.facebook.com/v19.0/me/permissions?access_token={token}"
res_perm = requests.get(perm_url)
print(f"Permissions Status: {res_perm.status_code}")
print(f"Permissions Data: {res_perm.text}")
