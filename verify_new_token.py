import os
import requests
from dotenv import load_dotenv

load_dotenv()

# The new token provided by the user
new_token = "EAAW4uaZB5pmkBRBcIQi0DokQatkR5MKuiMZAjrzDvZBop2ZAMkq5rYkEiTBXE8cvEbmYc4ZC2MKOOPZBHzduK5R0VEwm9lriXjOGU8hlTQj2LmJSqGUhuZCAnZBWlC7waKZAamO4XUsI0YIXZBdpR7ChnKjN4k94ZCUaMslXT4YJDLhaqg8VRPN5mZB2Pt5zVD9AWaqeZAQP0MQzWD7XzdEVOctlZC8nsBKvqtNiQN0jYZD"

print("--- TOKEN VERIFICATION V15 ---")
# Check 'me' endpoint to see WHO this token represents
url = f"https://graph.facebook.com/v19.0/me?access_token={new_token}&fields=name,id"
res = requests.get(url)
print(f"Me Endpoint: {res.status_code}")
print(f"Me Data: {res.text}")

# Check permissions
perm_url = f"https://graph.facebook.com/v19.0/me/permissions?access_token={new_token}"
res_perm = requests.get(perm_url)
print(f"\nPermissions: {res_perm.status_code}")
print(f"Permissions Data: {res_perm.text}")
