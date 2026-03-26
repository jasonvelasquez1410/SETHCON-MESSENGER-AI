import requests
import json

base_url = "http://localhost:8000"

def test_list_clients():
    print("Testing /api/admin/clients...")
    try:
        res = requests.get(f"{base_url}/api/admin/clients")
        print(f"Status: {res.status_code}")
        print(f"Response: {json.dumps(res.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

def test_sync_leads():
    print("\nTesting /api/admin/sync_leads...")
    try:
        res = requests.get(f"{base_url}/api/admin/sync_leads")
        print(f"Status: {res.status_code}")
        print(f"Response: {json.dumps(res.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_list_clients()
    test_sync_leads()
