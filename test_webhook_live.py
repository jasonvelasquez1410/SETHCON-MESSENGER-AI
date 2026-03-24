import requests
import json

url = "https://sethcon-messenger-ai.vercel.app/api/webhook"
payload = {
    "object": "page",
    "entry": [
        {
            "id": "PAGE_ID",
            "time": 123456789,
            "messaging": [
                {
                    "sender": {"id": "USER_ID"},
                    "recipient": {"id": "PAGE_ID"},
                    "timestamp": 123456789,
                    "message": {"text": "hi diagnostic test"}
                }
            ]
        }
    ]
}

print(f"Sending mock webhook to {url}...")
try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text}")
except Exception as e:
    print(f"Error: {e}")
