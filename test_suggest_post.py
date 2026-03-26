import requests
import json
import time

base_url = "http://localhost:8000"

def test_suggest_post():
    print("Testing /api/admin/suggest_post with custom context...")
    payload = {
        "context": "it_solutions",
        "custom_context": "Solar panel installation for businesses in Cagayan de Oro"
    }
    try:
        res = requests.post(f"{base_url}/api/admin/suggest_post", json=payload)
        print(f"Status: {res.status_code}")
        print(f"Response: {res.json()}")
        
        # Wait for background task to complete
        print("Waiting for background task (10s)...")
        time.sleep(10)
        
        # Check draft
        res_draft = requests.get(f"{base_url}/api/api/draft") # Wait, I should check the draft endpoint
        # Ah, the endpoint in App.jsx is /api/draft
        res_draft = requests.get(f"{base_url}/api/draft")
        print(f"Draft Response: {res_draft.status_code}")
        print(f"Draft Content: {res_draft.json().get('draft', 'NO DRAFT')}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_suggest_post()
