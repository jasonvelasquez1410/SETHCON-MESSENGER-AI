import requests
import json

url = "http://127.0.0.1:8000/api/webhook"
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
                    "message": {
                        "sticker_id": 369239263222822
                    }
                }
            ]
        }
    ]
}

print(f"Sending mock Like sticker to {url}...")
try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text}")
except Exception as e:
    print(f"Error: {e}")
