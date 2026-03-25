import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("FB_PAGE_ACCESS_TOKEN")

if not token:
    print("TOKEN MISSING")
else:
    url = "https://graph.facebook.com/v19.0/me/conversations"
    params = {"access_token": token, "fields": "participants,updated_time,unread_count,messages{message,from,created_time}"}
    try:
        res = requests.get(url, params=params)
        print(f"Status: {res.status_code}")
        print(f"Headers: {res.headers}")
        try:
            print(f"JSON: {res.json()}")
        except:
            print(f"TEXT: {res.text}")
    except Exception as e:
        print(f"Error: {e}")
