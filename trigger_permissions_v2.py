import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("❌ ERROR: FB_PAGE_ACCESS_TOKEN not found in .env")
else:
    print("🚀 Running Intensive Permission Trigger (V2)...")
    
    # We use various endpoints that should be accessible with standard/basic access
    # but are related to the permissions we want to unlock.
    endpoints = [
        ("GET", "me?fields=id,name,category,link"),
        ("GET", "me/feed?fields=id,message,created_time&limit=2"),
        ("GET", "me/conversations?fields=id,updated_time,unread_count&limit=2"),
        ("GET", "me/photos?fields=id&limit=1"),
        ("GET", "me/albums?fields=id,name&limit=1"),
        ("GET", "me/subscribed_apps")
    ]
    
    for method, ep in endpoints:
        url = f"https://graph.facebook.com/v19.0/{ep}&access_token={token}"
        try:
            if method == "GET":
                res = requests.get(url)
            print(f"✅ {method} {ep}: Status {res.status_code}")
            
            # Deep dive into feed to find a commentable object
            if "me/feed" in ep and res.status_code == 200:
                posts = res.json().get("data", [])
                for post in posts:
                    p_id = post["id"]
                    # Call comments endpoint for this post
                    c_url = f"https://graph.facebook.com/v19.0/{p_id}/comments?access_token={token}"
                    res_c = requests.get(c_url)
                    print(f"   ∟ ✅ GET {p_id}/comments: Status {res_c.status_code}")
        except Exception as e:
            print(f"❌ Failed to call {ep}: {e}")

    print("\n🎉 Intensive trigger finished. Please wait 2-3 minutes and REFRESH your browser.")
    print("💡 If still greyed out, try clicking 'Learn about testing' in that tooltip for FB's specific test guide.")
