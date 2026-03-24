import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

SYSTEM_PROMPT = "You are the AI Assistant for SETHCON Technologies Corp."

def get_ai_response_sync(user_message):
    if not api_key:
        print("API KEY missing")
        return
    
    try:
        genai.configure(api_key=api_key, transport='rest')
        # Exact same call as Messenger
        model_name = 'models/gemini-2.0-flash'
        print(f"Attempting {model_name}...")
        model = genai.GenerativeModel(model_name, system_instruction=SYSTEM_PROMPT)
        response = model.generate_content(user_message)
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"FAILED with {model_name}: {e}")

if __name__ == "__main__":
    print("--- Diagnostic Tool: Gemini 2.0 Check ---")
    get_ai_response_sync("hi")
