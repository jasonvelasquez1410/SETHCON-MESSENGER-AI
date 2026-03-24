import requests
import json
import time

url = "http://127.0.0.1:8000/api/webhook"
payload = {
    "object": "page",
    "entry": [
        {
            "id": "111141923698627",
            "time": int(time.time()),
            "changes": [
                {
                    "field": "feed",
                    "value": {
                        "item": "comment",
                        "verb": "add",
                        "comment_id": "MOCK_COMMENT_ID_123",
                        "post_id": "MOCK_POST_ID_456",
                        "from": {
                            "id": "MOCK_USER_ID_789",
                            "name": "Kristine Lustre-Dagooc"
                        },
                        "message": "How much po?"
                    }
                }
            ]
        }
    ]
}

print(f"Sending mock comment webhook to {url}...")
try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text}")
except Exception as e:
    print(f"Error: {e}")
