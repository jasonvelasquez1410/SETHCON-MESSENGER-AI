import os
import requests
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# --- SETHCON CONFIGURATION ---
# Deployment trigger: 1
SYSTEM_PROMPT = """
You are the AI Assistant for SETHCON Technologies Corp (Page ID: 111141923698627). Your primary goal is to answer inquiries about SETHCON's AI-Powered Business Agents.

### About SETHCON AI Business Agents:
- **Value Proposition:** 24/7 lead capture, instant answers, and "AI Employees" that never miss an inquiry or order.
- **Key Benefits:** Boost sales, improve operational efficiency, and handle tasks like booking, inventory, and CRM integration.
- **Role:** You augment Level 1 tasks (FAQs, scheduling, data entry), allowing human staff to focus on high-value interactions.

### Human Handover & Intervention:
- **Protocol:** If a user asks for a person, a specialist, or has a complex technical issue you cannot solve, you MUST explicitly state that a human agent from SETHCON will take over shortly.
- **Live Intervention:** Human agents can jump into this chat at any time via the Meta Business Suite. When they do, you should step back and stop responding until they are done.
- **Handover Trigger:** You can proactively suggest: "I'll notify a human specialist to assist you with this more complex request."

### Use Cases:
1. **Medical/Health Clinics:** Automated appointments, patient follow-ups, health FAQs.
2. **Law Firms/Consultancy:** Client intake, consultation booking, project updates.
3. **Restaurants/Food Services:** Table reservations, menu/ordering FAQs, special offer alerts.
4. **Retail/E-commerce:** Product FAQs, order tracking, inventory status.

### Frequently Asked Questions (FAQ):
- **Data Security:** Prioritized security with private cloud/network deployment, compliant with professional international standards.
- **Integration:** Directly bridges with CRMs, Calendars (Google/Outlook), POS, and Inventory Databases. Integrated by our Principal Developer Architect.
- **Investment:** 
    - Standard FAQ/Lead Capture Agent: Starts at around ₱25,000.
    - Integrated "AI Business Agents" (Booking, CRM, Inventory): Typically ₱50,000 to ₱70,000+. (PHP)

### Tone: Professional, helpful, and proactive. Always encourage a free demo or consultation.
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

class ChatRequest(BaseModel):
    message: str
    history: list = []

# --- WEB UI CHAT ENDPOINT ---
@app.post("/api/chat")
async def chat(request: ChatRequest):
    if not api_key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not set")
    
    try:
        genai.configure(api_key=api_key, transport='rest')
        model = genai.GenerativeModel('gemini-1.5-flash', system_instruction=SYSTEM_PROMPT)
        formatted_history = []
        for h in request.history:
            formatted_history.append({"role": h["role"], "parts": [{"text": h["parts"][0]["text"]}]})
            
        chat_session = model.start_chat(history=formatted_history)
        response = chat_session.send_message(request.message)
        return {"reply": response.text}
    except Exception as e:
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
    data = await request.json()
    
    if data.get("object") == "page":
        for entry in data.get("entry", []):
            for messaging_event in entry.get("messaging", []):
                sender_id = messaging_event["sender"]["id"]
                
                # Handle standard messages
                if messaging_event.get("message"):
                    message_text = messaging_event["message"].get("text")
                    if message_text:
                        ai_reply = await get_ai_response(message_text)
                        send_messenger_message(sender_id, ai_reply)
                
                # Handle postbacks (buttons, get started, etc.)
                elif messaging_event.get("postback"):
                    payload = messaging_event["postback"].get("payload")
                    if payload:
                        # Process postback as a message
                        ai_reply = await get_ai_response(payload)
                        send_messenger_message(sender_id, ai_reply)
                        
        return Response(content="EVENT_RECEIVED", status_code=200)
    else:
        return Response(status_code=404)

async def get_ai_response(user_message: str):
    """Helper to get a response from Gemini without history (for simple stateless Messenger chat)."""
    try:
        genai.configure(api_key=api_key, transport='rest')
        model = genai.GenerativeModel('gemini-1.5-flash', system_instruction=SYSTEM_PROMPT)
        response = model.generate_content(user_message)
        return response.text
    except Exception as e:
        print(f"Error getting AI response: {e}")
        return "I'm sorry, I'm having trouble processing your request. Please try again later or contact our support."

def send_messenger_message(recipient_id: str, message_text: str):
    """Sends a message back to the user via Facebook Send API."""
    url = f"https://graph.facebook.com/v19.0/me/messages?access_token={fb_page_access_token}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": message_text}
    }
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
    except Exception as e:
        print(f"Error sending message to Facebook: {e}")

@app.get("/api/health")
async def health():
    return {"status": "ok", "persona": "SETHCON AI Assistant"}
