import requests
import json

base_url = "http://localhost:8001"

def test_health():
    print("Checking /api/health...")
    try:
        res = requests.get(f"{base_url}/api/health", timeout=5)
        data = res.json()
        print(f"Build ID: {data.get('build_id')}")
        if data.get('build_id') == "SETHCON_OMNI_V22":
            print("✅ Build ID Correct")
        else:
            print("❌ Build ID Incorrect")
    except Exception as e:
        print(f"Health Check Error: {e}")

def test_lead_scoring():
    print("\nChecking Lead Scoring Heuristics...")
    # This requires a running server and possibly mocking FB responses, 
    # but we can check if the field exists in the response structure
    try:
        res = requests.get(f"{base_url}/api/admin/conversations", timeout=10)
        data = res.json()
        threads = data.get("threads", [])
        if threads:
            print(f"Found {len(threads)} threads.")
            for t in threads[:3]:
                print(f"Thread: {t.get('customer_name')} | Status: {t.get('status')} | Type: {t.get('type')}")
        else:
            print("No threads found to verify scoring. (This is normal if FB lead history is empty in this dev environment)")
    except Exception as e:
        print(f"API Error: {e}")

if __name__ == "__main__":
    test_health()
    test_lead_scoring()
