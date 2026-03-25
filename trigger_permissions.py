import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("❌ ERROR: FB_PAGE_ACCESS_TOKEN not found in .env")
else:
    print("🚀 Triggering Test API Calls to activate permissions...")
    
    endpoints = [
        "me?fields=id,name,category",
        "me/feed?limit=5",
        "me/conversations?limit=5",
        "me/subscribed_apps"
    ]
    
    for ep in endpoints:
        url = f"https://graph.facebook.com/v19.0/{ep}&access_token={token}"
        try:
            res = requests.get(url)
            print(f"✅ Called {ep}: Status {res.status_code}")
            # If we have a post, try to read its comments specifically
            if "me/feed" in ep and res.status_code == 200:
                data = res.json().get("data", [])
                if data:
                    post_id = data[0]["id"]
                    comment_url = f"https://graph.facebook.com/v19.0/{post_id}/comments?access_token={token}"
                    res_c = requests.get(comment_url)
                    print(f"✅ Called {post_id}/comments: Status {res_c.status_code}")
        except Exception as e:
            print(f"❌ Failed to call {ep}: {e}")

    print("\n🎉 Done! Facebook has now received 'successful test API calls'.")
    print("👉 Please refresh your Facebook Developer Portal page in a few minutes.")
    print("⚠️ Note: Facebook says it can take up to 24 hours, but often it's much faster.")
