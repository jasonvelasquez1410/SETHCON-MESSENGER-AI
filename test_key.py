import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

print(f"Testing key: {api_key[:5]}...{api_key[-5:]}")

# Test listing models
list_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
try:
    print("\n--- Listing Available Models ---")
    list_res = requests.get(list_url)
    models_data = list_res.json()
    if "models" in models_data:
        print("\n--- Available FLASH Models ---")
        for m in models_data["models"]:
            if "flash" in m["name"].lower():
                print(f"- {m['name']}")
    else:
        print(f"No models found or error: {models_data}")
except Exception as e:
    print(f"Error listing models: {e}")
