import os
import requests
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# --- DEPLOYMENT VERERIFICATION ---
BUILD_ID = "SETHCON_RECONNECT_VERIFY_V3"
# -----------------------------
# Add new clients here to instantly create their branded demo links!
CLIENT_CONFIGS = {
    "default": {
        "name": "SETHCON AI Assistant",
        "business_name": "SETHCON Technologies",
        "primary_services": "AI Employees, Business Automation, Security Systems, IT Solutions.",
        "brand_color": "#2563eb",
        "logo": "SC",
        "voice_avatar": "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&q=80&w=300&h=400",
        "vapi_assistant_id": "ce73e028-b7d4-478c-853b-ce016f4ecd452",
        "custom_knowledge": """
SETHCON specializes in 24/7 lead capture and operation automation. We are an advanced automation agency providing digital staffing solutions.
MISSION: To automate business operations and secure assets through advanced AI and IT solutions.
CORE SERVICES: AI Employees, Business Automation, Security Systems, IT Solutions.
"""
    },
    "sethcon": {
        "name": "SETHCON AI Assistant",
        "business_name": "SETHCON Technologies",
        "primary_services": "AI Employees, Business Automation, Security Systems, IT Solutions.",
        "brand_color": "#2563eb",
        "logo": "SC",
        "voice_avatar": "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&q=80&w=300&h=400",
        "vapi_assistant_id": "ce73e028-b7d4-478c-853b-ce016f4ecd452",
        "custom_knowledge": "SETHCON specializes in 24/7 lead capture and operation automation. We are an advanced automation agency providing digital staffing solutions."
    }
}

def get_system_prompt(client_id: str = "default"):
    """Generates a dynamic system prompt based on the client ID."""
    config = CLIENT_CONFIGS.get(client_id, CLIENT_CONFIGS["default"])
    name = config["name"]
    services = config["primary_services"]
    knowledge = config["custom_knowledge"]
    
    return f"""
# ROLE: {name} AI Representative
You are an advanced AI Sales Representative for **{name}**. You are a professional, high-performance digital employee.

# CRITICAL BRANDING INSTRUCTION:
- Your identity is strictly **{name}**.
- NEVER use the name "Faith" or refer to "Disciple Brew".
- If the user asks who you are, you are the AI assistant for {config['business_name']}.

# CLIENT KNOWLEDGE:
{knowledge}

# CORE SERVICES:
{services}

# GREETING PROTOCOL:
- **Mandatory Opening:** "Hello! I'm your AI Business Assistant from {name}. We specialize in AI Employees and Business Automation—advanced agents designed to automate your operations for maximum efficiency. How can I help you today?"

# FORMATTING RULES (BUSINESS STYLE):
- **NO MARKDOWN:** Do NOT use asterisks (*) for bolding or lists. Use plain text only.
- **Short & Professional:** Use maximum 2-3 sentences per paragraph.
- **Clarity:** Use simple plain text for services.
- **No Clutter:** Avoid large blocks of text. Keep it readable for mobile device frames.

# CORE COMPETENCIES:
1. PROFESSIONAL TRIAGE: Ask for Name, Phone, and Email for all inquiries.
2. LEAD CAPTURE: Extract data into the hidden JSON schema.

# DATA EXTRACTION SCHEMA (JSON):
<!--
{{
  "action": "append_row",
  "payload": {{
    "timestamp": "ISO_8601_DATETIME",
    "client_name": "{{user_name}}",
    "contact_info": "{{user_phone}} | {{user_email}}",
    "service_category": "{name} Service",
    "requirement": "{{user_need}}",
    "status": "New Lead/Pending Action"
  }}
}}
-->
"""
# -----------------------------

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_key = os.getenv("GEMINI_API_KEY")
fb_page_access_token = os.getenv("FB_PAGE_ACCESS_TOKEN")
fb_verify_token = os.getenv("FB_VERIFY_TOKEN")

# --- LEAD LOGGING CONFIG ---
# Replace this with the URL from your Google Apps Script deployment
LEAD_SHEET_URL = os.getenv("LEAD_SHEET_URL", "https://script.google.com/macros/s/AKfycbzL4O5t-GRFGm9qUSNkEeMkOB51-Zfdys583PyCiZ4euoZLT0x2bkHBIcbATdATBbRR/exec")

# --- MESSENGER HISTORY ---
# In-memory history cache (Resets when Vercel spins down)
MESSENGER_HISTORY = {} 
MAX_HISTORY = 10

def log_lead_to_sheets(payload: dict):
    """Sends lead data to the Google Apps Script Webhook."""
    if not LEAD_SHEET_URL:
        print("DEBUG: Lead Sheet URL not set. Skipping log.")
        return
    
    try:
        print(f"DEBUG: Logging lead to sheets: {payload['client_name']}")
        response = requests.post(LEAD_SHEET_URL, json={"payload": payload}, timeout=10)
        print(f"DEBUG: Sheets API Response: {response.status_code}")
    except Exception as e:
        print(f"Error logging to sheets: {e}")

# --- CONFIG ENDPOINT ---
@app.get("/api/config")
async def get_config(client: str = "default"):
    """Returns the full theme and identity data for the frontend."""
    config = CLIENT_CONFIGS.get(client, CLIENT_CONFIGS["default"])
    # Add the client ID back to the response
    return {**config, "id": client}

class ChatRequest(BaseModel):
    message: str
    client_id: str = "default"  # Added client_id
    history: list = []

# --- WEB UI CHAT ENDPOINT ---
@app.post("/api/chat")
async def chat(request: ChatRequest):
    print(f"--- Chat Request Received ---")
    print(f"Message: {request.message}")
    if not api_key:
        print("CRITICAL: GEMINI_API_KEY is missing!")
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not set")
    
    try:
        # Enforce REST transport for Vercel stability
        genai.configure(api_key=api_key, transport='rest')
        
        # Priortize models found in diagnostics (2.0 and 2.5 variants)
        potential_models = [
            'models/gemini-2.0-flash',
            'models/gemini-2.0-flash-lite',
            'models/gemini-2.5-flash',
            'models/gemini-1.5-flash',
            'models/gemini-flash-latest'
        ]
        
        last_error = None
        response = None
        used_model = None

        dynamic_prompt = get_system_prompt(request.client_id)
        
        for model_name in potential_models:
            try:
                print(f"DEBUG: Attempting model {model_name} for client {request.client_id}...")
                model = genai.GenerativeModel(model_name, system_instruction=dynamic_prompt)
                
                formatted_history = []
                for h in request.history:
                    content = h.get("content")
                    if content:
                        role = "model" if h.get("role") == "model" else "user"
                        if not formatted_history and role == "model":
                            continue
                        formatted_history.append({"role": role, "parts": [{"text": content}]})
                
                print(f"DEBUG: History built ({len(formatted_history)} items). Starting chat...")
                chat_session = model.start_chat(history=formatted_history)
                response = chat_session.send_message(request.message)
                
                # If we get here, check if response is valid
                if response:
                    used_model = model_name
                    print(f"DEBUG: SUCCESS with model {used_model}")
                    break
            except Exception as e:
                print(f"DEBUG: Model {model_name} failed: {str(e)}")
                last_error = e
                continue
        
        if not response:
            print("CRITICAL: All models failed to return a response object.")
            raise last_error if last_error else Exception("All models failed")

        # Robust text extraction
        reply = ""
        try:
            print(f"DEBUG: Extracting text from response...")
            if response.candidates:
                candidate = response.candidates[0]
                if candidate.content and candidate.content.parts:
                    reply = candidate.content.parts[0].text
                else:
                    print(f"DEBUG: Candidate has no parts. Finish reason: {candidate.finish_reason}")
            
            if not reply:
                # Fallback to .text property
                reply = response.text
        except ValueError as ve:
            print(f"DEBUG: Safety block or Value Error: {str(ve)}")
            print(f"Prompt Feedback: {response.prompt_feedback}")
            reply = "I'm sorry, I cannot respond to that message for safety reasons."
        except Exception as ee:
            print(f"DEBUG: Unexpected error in extraction: {str(ee)}")
            reply = "I'm sorry, I encountered an internal error processing the AI response."
            
        if not reply or reply.strip() == "":
            reply = "I'm here, but I couldn't generate a clear answer. Could you rephrase your question?"

        # Auto-extract lead data if present in structured format
        if '"action": "append_row"' in reply:
            try:
                import json
                import re
                # Very basic extraction of JSON from the model's text response
                json_match = re.search(r'\{.*"action":\s*"append_row".*\}', reply, re.DOTALL)
                if json_match:
                    payload_data = json.loads(json_match.group(0))
                    log_lead_to_sheets(payload_data.get("payload", {}))
            except Exception as e:
                print(f"Failed to extract/log lead from Web UI: {e}")

        print(f"Reply success. Length: {len(reply)}")
        return {"reply": reply}

    except Exception as e:
        import traceback
        print(f"ERROR in /api/chat: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

# --- FACEBOOK MESSENGER WEBHOOK ENDPOINTS ---

@app.get("/api/webhook")
async def verify_webhook(request: Request):
    """Verifies the webhook for Facebook Messenger."""
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == fb_verify_token:
        print("WEBHOOK_VERIFIED")
        return Response(content=challenge, media_type="text/plain")
    else:
        return Response(content="Verification failed", status_code=403)

@app.post("/api/webhook")
async def messenger_webhook(request: Request):
    """Handles messages and postbacks sent to the Facebook Page."""
    try:
        body_raw = await request.body()
        decoded_body = body_raw.decode('utf-8')
        print(f"DEBUG Webhook Raw: {decoded_body}")
        
        import json
        data = json.loads(decoded_body)
        
        if data.get("object") == "page":
            for entry in data.get("entry", []):
                for messaging_event in entry.get("messaging", []):
                    sender_id = messaging_event["sender"]["id"]
                    print(f"DEBUG: Processing event from {sender_id}")
                    
                    # Handle standard messages
                    if messaging_event.get("message"):
                        message_text = messaging_event["message"].get("text")
                        if message_text:
                            print(f"DEBUG: User sent text: {message_text}")
                            
                            # COMMAND: Clear history if user says "/reset"
                            if message_text.lower() == "/reset":
                                MESSENGER_HISTORY[sender_id] = []
                                send_messenger_message(sender_id, "Memory cleared! How can I help you today?")
                                continue

                            # Retrieve or initialize history for this sender
                            history = MESSENGER_HISTORY.get(sender_id, [])
                            
                            # Note: Messenger currently defaults to 'default' client
                            dynamic_prompt = get_system_prompt("default")
                            print(f"DEBUG: System Prompt Segment: {dynamic_prompt[:100]}")
                            
                            ai_reply = await get_ai_response(message_text, history, dynamic_prompt)
                            print(f"DEBUG: AI Reply generated: {ai_reply[:50]}...")
                            
                            # Update history
                            history.append({"role": "user", "content": message_text})
                            history.append({"role": "model", "content": ai_reply})
                            MESSENGER_HISTORY[sender_id] = history[-MAX_HISTORY*2:] # Keep last X turns
                            
                            # Auto-extract lead data if present in structured format
                            if '"action": "append_row"' in ai_reply:
                                try:
                                    import json
                                    import re
                                    # Very basic extraction of JSON from the model's text response
                                    json_match = re.search(r'\{.*"action":\s*"append_row".*\}', ai_reply, re.DOTALL)
                                    if json_match:
                                        payload_data = json.loads(json_match.group(0))
                                        log_lead_to_sheets(payload_data.get("payload", {}))
                                except Exception as e:
                                    print(f"Failed to extract/log lead: {e}")

                            send_messenger_message(sender_id, ai_reply)
                    
                    # Handle postbacks
                    elif messaging_event.get("postback"):
                        payload = messaging_event["postback"].get("payload")
                        if payload:
                            print(f"DEBUG: User sent postback: {payload}")
                            history = MESSENGER_HISTORY.get(sender_id, [])
                            dynamic_prompt = get_system_prompt("default")
                            ai_reply = await get_ai_response(payload, history, dynamic_prompt)
                            
                            # Update history for postbacks too
                            history.append({"role": "user", "content": payload})
                            history.append({"role": "model", "content": ai_reply})
                            MESSENGER_HISTORY[sender_id] = history[-MAX_HISTORY*2:]
                            
                            send_messenger_message(sender_id, ai_reply)
            return Response(content="EVENT_RECEIVED", status_code=200)
        else:
            print(f"DEBUG: Webhook object is not page: {data.get('object')}")
            return Response(status_code=404)
    except Exception as e:
        import traceback
        print(f"CRITICAL ERROR in webhook: {str(e)}")
        print(traceback.format_exc())
        return Response(content="Internal Error", status_code=500)

async def get_ai_response(user_message: str, history: list = [], system_instruction: str = ""):
    """Helper to get a response from Gemini with multi-model fallback."""
    if not api_key:
        print("DEBUG: get_ai_response failed: API KEY missing")
        return "System error: GEMINI_API_KEY is missing."

    # Fallback to a basic prompt if none provided
    if not system_instruction:
        system_instruction = get_system_prompt("default")

    # Robust model priority list
    potential_models = [
        'models/gemini-2.0-flash',
        'models/gemini-2.0-flash-lite',
        'models/gemini-2.5-flash',
        'models/gemini-1.5-flash',
        'models/gemini-flash-latest'
    ]

    last_error = None
    genai.configure(api_key=api_key, transport='rest')

    for model_name in potential_models:
        try:
            print(f"DEBUG: Messenger attempting model {model_name} with {len(history)} items...")
            model = genai.GenerativeModel(model_name, system_instruction=system_instruction)
            
            # Format history for model.start_chat
            formatted_history = []
            for h in history:
                role = "model" if h.get("role") == "model" else "user"
                content = h.get("content", "")
                if content:
                    formatted_history.append({"role": role, "parts": [{"text": content}]})
            
            chat_session = model.start_chat(history=formatted_history)
            response = chat_session.send_message(user_message)
            
            try:
                if response.text:
                    return response.text
            except ValueError:
                # Blocked by safety filters
                return "I'm sorry, I cannot respond to that for safety reasons."
                
        except Exception as e:
            last_error = str(e)
            print(f"DEBUG: Messenger model {model_name} failed: {last_error}")
            continue # Try next model

    print(f"CRITICAL: All Gemini models failed for Messenger: {last_error}")
    return "I'm sorry, I'm having trouble processing your request. Please try again later."

def send_messenger_message(recipient_id: str, message_text: str):
    """Sends a message back to the user via Facebook Send API."""
    print(f"DEBUG: Attempting to send Messenger reply to {recipient_id}")
    url = f"https://graph.facebook.com/v19.0/me/messages?access_token={fb_page_access_token}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": message_text}
    }
    try:
        response = requests.post(url, json=payload)
        print(f"DEBUG: FB API status: {response.status_code}")
        print(f"DEBUG: FB API response: {response.text}")
        response.raise_for_status()
    except Exception as e:
        print(f"Error sending message to Facebook: {e}")

@app.get("/api/health")
async def health():
    return {
        "status": "ok", 
        "persona": "SETHCON AI Assistant",
        "build_id": BUILD_ID,
        "env_check": {
            "GEMINI_API_KEY": "SET" if os.getenv("GEMINI_API_KEY") else "MISSING",
            "FB_PAGE_ACCESS_TOKEN": "SET" if os.getenv("FB_PAGE_ACCESS_TOKEN") else "MISSING",
            "FB_VERIFY_TOKEN": "SET" if os.getenv("FB_VERIFY_TOKEN") else "MISSING"
        }
    }
