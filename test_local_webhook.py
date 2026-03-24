import requests
import json
import time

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
                    "message": {"text": "hi local test"}
                }
            ]
        }
    ]
}

print(f"Sending mock webhook to {url}...")
start_time = time.time()
try:
    response = requests.post(url, json=payload)
    end_time = time.time()
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text}")
    print(f"Response Time: {end_time - start_time:.2f}s")
    
    if response.status_code == 200:
        print("Webhook accepted immediately. Checking if background task proceeds (check server logs)...")
    else:
        print("Webhook failed.")
except Exception as e:
    print(f"Error: {e}")
