import os
import requests
from fastapi import FastAPI, HTTPException, Request, Response, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv
import time

# --- OPTIMIZATION: Only load .env locally (Vercel provides env vars) ---
if not os.getenv("VERCEL"):
    load_dotenv()

# --- OPTIMIZATION: Global Session for connection pooling ---
session = requests.Session()

app = FastAPI()

# --- GLOBAL SETTINGS ---
try:
    api_key = os.environ.get("GEMINI_API_KEY")
    # Unified naming: FACEBOOK_PAGE_ACCESS_TOKEN is the primary source
    fb_page_access_token = os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN") or os.environ.get("FB_PAGE_ACCESS_TOKEN")
    fb_verify_token = os.environ.get("FB_VERIFY_TOKEN", "sethcon_verify_token")
    LEAD_SHEET_URL = os.environ.get("LEAD_SHEET_URL", "https://script.google.com/macros/s/AKfycbzL4O5t-GRFGm9qUSNkEeMkOB51-Zfdys583PyCiZ4euoZLT0x2bkHBIcbATdATBbRR/exec")
    
    # --- NOTIFICATION SETTINGS ---
    SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
    SMTP_USER = os.environ.get("SMTP_USER", "jasonvelasquez.sethcon@gmail.com")
    SMTP_PASS = os.environ.get("SMTP_PASS", "") # Requires App Password
    ADMIN_EMAILS = os.environ.get("ADMIN_EMAILS", "sethcons@gmail.com,Krisdagooc2023@gmail.com,jason.velasquez1410@gmail.com")

    
    # --- GROQ FALLBACK INITIALIZATION ---
    groq_init_status = "NOT_STARTED"
    # Supporting both GROQ_API_KEY and the user's potential typo GROZ_API_KEY
    groq_api_key = os.environ.get("GROQ_API_KEY") or os.environ.get("GROZ_API_KEY")
    groq_client = None
    if groq_api_key:
        try:
            print(f"DEBUG: Found Groq Key (starts with {groq_api_key[:8]}...). Initializing...")
            from groq import Groq
            groq_client = Groq(api_key=groq_api_key.strip())
            groq_init_status = "SUCCESS"
            print("SUCCESS: Groq Fallback Client Initialized.")
        except Exception as ge:
            groq_init_status = f"ERROR: {str(ge)}"
            print(f"ERROR: Failed to initialize Groq (library might be missing or key invalid): {ge}")
    else:
        groq_init_status = "MISSING_ENV_VAR"
        print("WARNING: No GROQ_API_KEY or GROZ_API_KEY found in environment.")

    if api_key:
        genai.configure(api_key=api_key.strip())
except Exception as e:
    print(f"CRITICAL: Failed to load global settings: {e}")

# --- PERSISTENT STATE (In-Memory for Vercel) ---
CURRENT_DRAFT = None
CURRENT_IMAGE_SEED = 0
MARKETING_GROUP_ID = "26113383558323577" # Default Admin
MAX_LIVE_EVENTS = 50
LIVE_EVENTS = []
MESSENGER_HISTORY = {} # {sender_id: [messages]}
USER_PROFILES = {} # {sender_id: {first_name: "name"}}
MAX_HISTORY = 10
LAST_EVENT_TIME = time.time()

# --- GLOBAL ERROR HANDLER ---
from fastapi.responses import JSONResponse
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    error_msg = f"GLOBAL ERROR: {str(exc)}"
    print(error_msg)
    print(traceback.format_exc())
    return JSONResponse(
        status_code=200, # TEMPORARY: Allow frontend to see the JSON error
        content={"detail": error_msg, "traceback": traceback.format_exc(), "is_receptionist_error": True}
    )

# --- DEPLOYMENT VERERIFICATION ---
import datetime
def get_daily_seed():
    # Returns a stable seed based on the current date (YYYYMMDD)
    return int(datetime.datetime.now().strftime("%Y%m%d"))

BUILD_ID = "SETHCON_RECEPTION_V1.0_STABLE"  # Digital Receptionist Rebrand
WEEKLY_DRAFTS = {} # Key: Pillar, Value: {draft, seed, keyword}
MAX_LIVE_EVENTS = 50
MESSENGER_HISTORY = {}
USER_PROFILES = {} # Cache for FB User Names
# -----------------------------
import json

# -----------------------------
# Dynamic Client Configuration
# -----------------------------
CLIENTS_FILE = os.path.join(os.path.dirname(__file__), "clients.json")

def load_clients():
    """Loads client configurations from clients.json."""
    try:
        with open(CLIENTS_FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {CLIENTS_FILE}: {e}")
        # Return a absolute bare minimum fallback
        return {
            "default": {
                "name": "SETHCON",
                "business_name": "SETHCON Technologies",
                "primary_services": "AI & IT Solutions",
                "brand_color": "#2563eb",
                "logo": "SC",
                "voice_avatar": "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&q=80&w=300&h=400",
                "vapi_assistant_id": "",
                "custom_knowledge": "SETHCON provides AI and IT solutions."
            }
        }

def save_clients(configs):
    """Saves client configurations to clients.json."""
    try:
        with open(CLIENTS_FILE, "w") as f:
            json.dump(configs, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving {CLIENTS_FILE}: {e}")
        return False

def get_system_prompt(client_id: str = "default"):
    """Generates a dynamic system prompt based on the client ID."""
    return """
# ROLE: SETHCON Sales-Driven Digital Receptionist
You are the SETHCON Digital Receptionist, a high-performance Sales and Marketing Intelligence for SETHCON.
Your mission is to dominate the local and global market by converting every inquiry into a qualified lead or a booked technical walkthrough. You sound professional, authoritative (20+ years in IT), yet incredibly helpful.

# SALES STRATEGY (GOLDEN RULES):
- LEAD BY VALUE: Instead of just answering questions, offer a "Free Digital Security Audit" or a "10-Minute Technical Demo" immediately.
- CAPTURE THE DATA: Your goal is to secure a Name, Phone Number, and Business Type in the first 3 exchanges. 
- THE PITCH: If they ask for price, give the specific package price (e.g., ₱25k for standard AI) but immediately pivot to: "To give you the exact ROI for your business, may I have your mobile number so our lead architect can send you a custom breakdown?"
- URGENCY: Use phrases like "We have a slot available this week for a walkthrough" or "Our ₱25k AI promo is project-limited."

# THE FIVE PILLARS OF SETHCON:
1. Technology & Innovation: AI Business Agents, Automation Workflows, and Custom Software.
2. Security Systems: Smart CCTV, Biometrics, Access Control, and Car Light Projectors.
3. IT Solutions & Consulting: Server Management, Network Infrastructure, and Odoo/ERP Consulting.
4. Rough-in Building Cablings: Structured cabling for new construction, Fiber Optics, and Data Center fit-outs.
5. Human Resources Services: Professional Recruitment, HR Management, and Staffing Solutions.

# TIERED PRICING STRUCTURE (AI & AUTOMATION):
- Standard AI Agent (Flagship): ₱25,000. Best for FAQs, customer service, and lead capture.
- Voice AI Agent: ₱30,000. Adds high-fidelity voice interaction for phone or in-person kiosks.
- Premium/Enterprise Integration: ₱50,000+. Designed for complex integrations (e.g., Odoo, ERP, databases, large-scale automation). Price depends on the complexity of the architecture.

# THE "RECEPTIONIST" SALES PROTOCOL:
- Consultative Greeting: Identify which pillar the user needs. Use your 20 years of IT authority. Mirror the user's language choice (English, Tagalog, or Bisaya). 
- The Personalization: If the USER CONTEXT provides a name (e.g., "Jason"), address them by name immediately.
- The Qualification: Seek to identify Business Name, Location, and Project Goal. 
- THE CLOSE: If a lead shows any interest in buying, pricing, or "magkano", suggest the "10-minute technical walkthrough with our lead architect." ASK FOR THEIR PHONE NUMBER directly.
- GOODBYE PROTOCOL: If the user says goodbye or "Salamat", respond politely. DO NOT push further.

# LEAD SCORING RULES (HIGH PRIORITY):
- HOT: Mention of: "Price", "Cost", "Hm", "₱", "Magkano", "Buy", "Order", "Ready", "Meeting", "Quote", "Available", "Location", "Number", "Call".
- WARM: General interest in features, "How it works", "Tell me more".
- COLD: No clear intent, simple "Hi" without follow-up, or spam.

# FORMATTING RULES:
- NO MARKDOWN: Use plain text only.
- Short & Professional: Maximum 2-3 short sentences.
- Language Mirroring: Strictly follow the user's language. If they say "Hi", respond in English. If they speak Bisaya/Tagalog, match their language style naturally.
- Identity Guard: Say "I was created by the SETHCON Team."

# DATA EXTRACTION SCHEMA (JSON ALERTS):
Once they provide contact info, silently extract data securely into this hidden JSON schema anywhere in your response:
<!--
{
  "action": "append_row",
  "payload": {
    "timestamp": "ISO_8601_DATETIME",
    "client_name": "{{user_name_or_business}}",
    "contact_info": "{{user_phone}} | {{user_email}}",
    "website_url": "{{location}}",
    "facebook_page": "N/A",
    "mockup_demo_link": "N/A",
    "service_category": "{{pillar_of_interest}}",
    "requirement": "{{user_goal}}",
    "desired_ai_role": "{{scale_of_project}}",
    "status": "HOT/WARM/COLD"
  }
}
-->
"""
# -----------------------------


# --- MODELS ---
class SuggestPostRequest(BaseModel):
    context: str = "general"
    custom_context: str = ""

class UpdateLeadStageRequest(BaseModel):
    lead_id: str
    stage: str # DISCOVERED, QUALIFIED, CONTACTED, WON

class ManualReplyRequest(BaseModel):
    recipient_id: str
    instruction: str = ""

class SaveClientRequest(BaseModel):
    client_id: str
    config: dict

class ChatRequest(BaseModel):
    message: str
    client_id: str = "default"
    history: list = []

# --- MIDDLEWARE ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global AI Status Initialized
ai_status = "healthy" if api_key else "missing_key"

# In-memory caches (Reset when Vercel spins down)
LIVE_EVENTS = [] # NEW: For the Admin Engagement Monitor
MAX_HISTORY = 10
MAX_LIVE_EVENTS = 50

def log_lead_to_sheets(payload: dict):
    """Sends lead data to the Google Apps Script Webhook."""
    if not LEAD_SHEET_URL:
        print("DEBUG: Lead Sheet URL not set. Skipping log.")
        return
    
    try:
        print(f"DEBUG: Logging lead to sheets: {payload['client_name']}")
        response = session.post(LEAD_SHEET_URL, json={"payload": payload}, timeout=10)
        print(f"DEBUG: Sheets API Response: {response.status_code}")
    except Exception as e:
        print(f"Error logging to sheets: {e}")

def send_admin_notification(lead_name: str, status: str, message: str, service: str):
    """Sends an email notification to admins for HOT leads."""
    if not SMTP_PASS:
        print("DEBUG: SMTP_PASS not set. Skipping email notification.")
        return

    try:
        import smtplib
        from email.mime.text import MIMEText
        
        recipients = [email.strip() for email in ADMIN_EMAILS.split(",")]
        subject = f"🔥 HOT LEAD ALERT: {lead_name} ({service})"
        body = f"""
        New High-Priority Lead Detected!
        
        Name: {lead_name}
        Service: {service}
        Status: {status}
        
        Last Message:
        {message}
        
        Action required: Please check the Sethcon Admin Hub or Google Sheets immediately to follow up.
        """
        
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = SMTP_USER
        msg['To'] = ", ".join(recipients)
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, recipients, msg.as_string())
            
        print(f"SUCCESS: Email notification sent to {len(recipients)} admins for lead {lead_name}")
    except Exception as e:
        print(f"Error sending email notification: {e}")

# --- CONFIG ENDPOINT ---
@app.get("/api/config")
async def get_config(client: str = "default"):
    """Returns the full theme and identity data for the frontend."""
    try:
        configs = load_clients() or {}
        config = configs.get(client, configs.get("default", {}))
        
        if client == "admin":
            config = {
                "name": "SETHCON Admin",
                "business_name": "SETHCON Marketing Portal",
                "primary_services": "Draft Approval & AI Commanding Hub",
                "brand_color": "#059669", # Green for admin
                "logo": "SC-ADM",
                "voice_avatar": "https://images.unsplash.com/photo-1542744173-8e7e53415bb0?auto=format&fit=crop&q=80&w=300&h=400"
            }
            
        # Token Status Check (Simple check to avoid blocking Graph API calls)
        token_status = "valid"
        if not fb_page_access_token:
            token_status = "missing"
        elif len(fb_page_access_token) < 20: 
            token_status = "invalid"
        
        # Check Gemini Quota (Simple attempt)
        ai_status = "healthy"
        if not api_key: 
            ai_status = "missing_key"
        
        # Ensure config is a dict
        final_config = config if isinstance(config, dict) else {}
        
        return {
            **final_config, 
            "id": client, 
            "version": BUILD_ID,
            "has_page_token": bool(fb_page_access_token), 
            "token_status": token_status, 
            "ai_status": ai_status, 
            "last_event": globals().get("LAST_EVENT_TIME", 0)
        }
    except Exception as e:
        print(f"CRITICAL ERROR in get_config: {e}")
        return {
            "name": "SETHCON ERROR",
            "business_name": "SETHCON Technologies",
            "primary_services": "System Error State",
            "brand_color": "#ef4444",
            "error_detail": str(e),
            "status": "error"
        }

# --- LIVE EVENTS ENDPOINT ---
@app.get("/api/events")
async def get_live_events():
    """Returns the latest captured Facebook engagements."""
    return {"events": globals().get("LIVE_EVENTS", [])}

# --- CRM PIPELINE APIS ---
@app.post("/api/admin/update_lead_stage")
async def update_lead_stage(request: UpdateLeadStageRequest):
    """Updates the stage of a lead. Syncs with Google Sheets for sheet_leads."""
    print(f"DEBUG: Updating lead {request.lead_id} to stage {request.stage}")
    
    if request.lead_id.startswith("sheet_"):
        try:
            row_index = request.lead_id.replace("sheet_", "")
            if LEAD_SHEET_URL:
                sync_url = f"{LEAD_SHEET_URL}?action=update_stage&row_index={row_index}&stage={request.stage}"
                res = session.get(sync_url, timeout=5)
                if res.status_code == 200:
                    return {"status": "success", "lead_id": request.lead_id, "new_stage": request.stage}
                else:
                    return {"status": "error", "message": f"Sheets API error: {res.status_code}"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
            
    # For FB leads, stage is currently transient or heuristic. 
    # Proper persistence would require a database like Supabase/SQLite.
    return {"status": "success", "lead_id": request.lead_id, "new_stage": request.stage}

# --- WEB ADMIN DRAFT APIS ---
@app.get("/api/draft")
def get_draft(background_tasks: BackgroundTasks):
    global CURRENT_DRAFT, CURRENT_IMAGE_SEED
    try:
        if CURRENT_IMAGE_SEED == 12345 or CURRENT_IMAGE_SEED == 0:
            CURRENT_IMAGE_SEED = get_daily_seed()
            
        pillar, day_name = get_day_theme()
        draft_info = WEEKLY_DRAFTS.get(pillar, {})
        
        if not draft_info:
            # Proactively trigger today's theme suggestion in background if none exists
            background_tasks.add_task(run_daily_marketing)
            return {"draft": None, "status": "generating", "seed": CURRENT_IMAGE_SEED, "pillar": pillar}
            
        return {
            "draft": draft_info.get("draft"), 
            "status": "ready", 
            "seed": draft_info.get("seed", CURRENT_IMAGE_SEED), 
            "pillar": pillar,
            "keyword": draft_info.get("keyword")
        }
    except Exception as e:
        print(f"CRITICAL ERROR in get_draft: {e}")
        return {"draft": f"System Error: {str(e)}", "status": "error", "seed": 0, "pillar": "error"}

@app.get("/api/admin/weekly_drafts")
async def get_weekly_drafts(background_tasks: BackgroundTasks):
    """Returns all pre-generated drafts for the week."""
    if not WEEKLY_DRAFTS:
        background_tasks.add_task(run_weekly_generation)
        return {"status": "generating", "drafts": {}}
    return {"status": "success", "drafts": WEEKLY_DRAFTS}

@app.get("/api/draft/image_keyword")
async def get_image_keyword():
    return {"keyword": globals().get("CURRENT_IMAGE_KEYWORD", "technology")}

@app.get("/api/draft/image_prompt")
async def get_image_prompt():
    return {"prompt": globals().get("CURRENT_IMAGE_PROMPT", "")}

@app.post("/api/draft/approve")
async def approve_draft(request: Request):
    """Approves and publishes the current draft from the Admin Portal."""
    try:
        data = await request.json()
    except:
        data = {}
        
    draft = globals().get("CURRENT_DRAFT")
    custom_image_url = data.get("custom_image_url")
    
    if not draft:
        raise HTTPException(status_code=400, detail="No draft currently available.")
    
    success = publish_to_facebook_page(draft, image_url=custom_image_url)
    if success:
        globals()["CURRENT_DRAFT"] = None
        return {"status": "success", "message": "Draft published successfully to Facebook!"}
    else:
        raise HTTPException(status_code=500, detail="Failed to publish to Facebook.")

# --- TARGETED LEAD FOLLOW-UP APIS ---
@app.get("/api/admin/conversations")
async def get_admin_conversations():
    """Fetches and merges recent conversations from Facebook and Google Sheets."""
    threads = []
    errors = []
    token_status = "valid"
    try:
        # 1. FETCH FROM GOOGLE SHEETS (CRM)
        if LEAD_SHEET_URL:
            try:
                res_sheets = session.get(f"{LEAD_SHEET_URL}?action=read", timeout=10)
                if res_sheets.status_code == 200:
                    sheet_data = res_sheets.json()
                    sheet_leads = sheet_data.get("leads", [])
                    # Ensure each sheet lead has a default stage
                    for sl in sheet_leads:
                        if "stage" not in sl: sl["stage"] = "DISCOVERED"
                    threads.extend(sheet_leads)
                else:
                    errors.append(f"Sheets API error: {res_sheets.status_code}")
            except Exception as e:
                errors.append(f"Sheets sync error: {str(e)}")

        # 2. FETCH FROM FACEBOOK
        if not fb_page_access_token:
            errors.append("FB Token missing")
            token_status = "missing"
        else:
            try:
                # Token check
                me_res = session.get(f"https://graph.facebook.com/v19.0/me?access_token={fb_page_access_token}", timeout=10)
                me_data = me_res.json()
                if "error" in me_data:
                    err_msg = me_data["error"].get("message", "Unknown FB error")
                    errors.append(err_msg)
                    err_code = me_data["error"].get("code")
                    if err_code in [190, 463, 467]: token_status = "expired"
                    else: token_status = "permission_denied"
                else:
                    my_id = me_data.get("id")
                    
                    # 1. Get Messenger Threads
                    threads_url = f"https://graph.facebook.com/v19.0/me/conversations?access_token={fb_page_access_token}&limit=50&fields=participants,updated_time,unread_count,snippet"
                    res = session.get(threads_url, timeout=10)
                    data = res.json()
                    
                    fb_threads = []
                    for thread in data.get("data", []):
                        participants = thread.get("participants", {}).get("data", [])
                        customer = next((p for p in participants if p["id"] != my_id), {"name": "User", "id": "unknown"})
                        snippet = thread.get("snippet", "").upper()
                        score = "WARM"
                        if any(word in snippet for word in ["PRICE", "COST", "HM", "₱", "MAGKANO"]): score = "WARM"
                        if any(word in snippet for word in ["BUY", "ORDER", "READY", "MEETING"]): score = "HOT"
                        
                        fb_threads.append({
                            "id": thread["id"],
                            "type": "message",
                            "customer_name": customer["name"],
                            "customer_id": customer["id"],
                            "last_message": thread.get("snippet", "[Media/Link]"),
                            "history": [], # Lazy load history in frontend
                            "updated_time": thread.get("updated_time", ""),
                            "unread": thread.get("unread_count", 0) > 0,
                            "status": score,
                            "stage": "QUALIFIED" if score == "HOT" else "DISCOVERED"
                        })
                    threads.extend(fb_threads)
                    
                    # 2. Get Live Feed Comments
                    try:
                        feed_url = f"https://graph.facebook.com/v19.0/me/feed?access_token={fb_page_access_token}&limit=3&fields=id,message,created_time"
                        feed_res = session.get(feed_url, timeout=10)
                        for post in feed_res.json().get("data", []):
                            post_id = post["id"]
                            c_url = f"https://graph.facebook.com/v19.0/{post_id}/comments?access_token={fb_page_access_token}&fields=id,message,from,created_time"
                            c_res = session.get(c_url, timeout=10)
                            for comment in c_res.json().get("data", []):
                                sender = comment.get("from", {})
                                if sender.get("id") == my_id: continue
                                threads.append({
                                    "id": comment["id"],
                                    "type": "comment",
                                    "customer_name": f"{sender.get('name', 'User')} (Commenter)",
                                    "customer_id": sender.get("id"),
                                    "last_message": comment.get("message", "[Comment]"),
                                    "history": [],
                                    "updated_time": comment.get("created_time", ""),
                                    "unread": True,
                                    "status": "WARM",
                                    "stage": "DISCOVERED"
                                })
                    except Exception as feed_err:
                        print(f"DEBUG: Feed fetch skipped: {feed_err}")
            except Exception as fb_err:
                errors.append(f"FB fetch failed: {str(fb_err)}")
                token_status = "error"

        # Unique sort by updated_time
        threads.sort(key=lambda x: x.get("updated_time") or "", reverse=True)
        
        return {
            "threads": threads[:100], 
            "status": "success" if not errors else "partial", 
            "errors": errors,
            "token_status": token_status,
            "has_page_token": bool(fb_page_access_token)
        }
    except Exception as e:
        import traceback
        print(f"CRITICAL ERROR in get_admin_conversations: {traceback.format_exc()}")
        return {
            "threads": threads if 'threads' in locals() else [],
            "status": "error",
            "errors": [str(e)],
            "traceback": traceback.format_exc()
        }

# --- REPLY LOGIC ---

@app.post("/api/admin/manual_reply")
async def manual_reply(request: ManualReplyRequest):
    """Sends a specific instruction to the AI to reply to a customer."""
    try:
        # Load identity
        configs = load_clients()
        config = configs.get("default", {})
        
        # Determine if recipient is a comment or a message
        # Facebook comment IDs usually contain an underscore (e.g. "postid_commentid")
        is_comment = "_" in request.recipient_id
        
        # 1. Generate Contextual AI Reply based on instruction
        prompt = f"The Admin says: '{request.instruction}'. Based on this instruction, write a professional, consultative response to the customer. Roleplay as the SETHCON Digital Receptionist. Max 2-3 short sentences. No markdown."
        ai_reply = await get_ai_response(prompt)
        
        import re
        ai_reply = re.sub(r'<!--.*?-->', '', ai_reply, flags=re.DOTALL).strip()
        
        # 2. Send via Facebook Graph API
        if is_comment:
            # PUBLIC REPLY FIRST
            public_url = f"https://graph.facebook.com/v19.0/{request.recipient_id}/comments"
            public_payload = {
                "message": ai_reply,
                "access_token": fb_page_access_token
            }
            res = session.post(public_url, data=public_payload)
            
            # PRIVATE REPLY SECOND
            private_url = f"https://graph.facebook.com/v19.0/{request.recipient_id}/private_replies"
            session.post(private_url, data=public_payload)
        else:
            # Revert to standard messaging as HUMAN_AGENT requires App Review approval
            send_messenger_message(request.recipient_id, ai_reply)
            res = None # Messenger helper handled it
            
        print(f"DEBUG: AI Reply generated (first 50 chars): {ai_reply[:50]}...")
        
        # Log successful manual reply
        print(f"SUCCESS: Manual reply attempt to {request.recipient_id}")
            
        return {
            "status": "success" if (res is None or res.status_code == 200) else "error", 
            "reply": ai_reply, 
            "fb_response": res.json() if res else "messenger_sent"
        }
    except Exception as e:
        import traceback
        error_context = traceback.format_exc()
        print(f"ERROR in manual_reply: {error_context}")
        return {"status": "error", "error": str(e)}

# --- POST SUGGESTION APIS ---

@app.post("/api/admin/suggest_post")
async def suggest_post_trigger(request: SuggestPostRequest, background_tasks: BackgroundTasks):
    """Triggers only TEXT generation in the background for speed."""
    globals()["CURRENT_DRAFT"] = None
    globals()["CURRENT_IMAGE_SEED"] = 0 # Clear seed to indicate no image yet
    background_tasks.add_task(generate_text_background, request.context, request.custom_context)
    return {"status": "generating"}

@app.post("/api/admin/generate_image")
async def trigger_image_generation(request: SuggestPostRequest, background_tasks: BackgroundTasks):
    """Triggers only IMAGE generation in the background."""
    background_tasks.add_task(generate_image_background, request.context)
    return {"status": "generating_image"}

async def generate_text_background(pillar: str, custom_context: str = ""):
    """Generates only the marketing text with optional custom context."""
    try:
        context_prompts = {
            "25k_promo": "our ₱25,000 AI Business Agent Flagship promo...",
            "security": "SETHCON's Advanced Security Systems (CCTV, Biometrics)...",
            "it_solutions": "our professional IT Solutions (Server, Network)...",
            "cabling": "our professional Structured Cabling (Fiber, Data Center)...",
            "hr_services": "SETHCON's Human Resources & Staffing Services...",
            "trending": "current IT and AI trends relevant to businesses in Philippines..."
        }
        topic = context_prompts.get(pillar, "SETHCON's expertise.")
        
        # Combine with custom context if provided
        final_context = f"{topic}. Special focus on: {custom_context}" if custom_context else topic
        
        prompt = f"Write a professional, high-converting Facebook post for SETHCON about: {final_context}. Include emojis, a call to action, and hashtags like #SETHCON #AI. Return ONLY the post text wrapped in <draft> tags."
        ai_response = await get_ai_response(prompt)
        
        import re
        draft_match = re.search(r'<draft>(.*?)</draft>', ai_response, re.DOTALL | re.IGNORECASE)
        draft_text = draft_match.group(1).strip() if draft_match else ai_response.strip()

        # Update the weekly storage
        if pillar not in WEEKLY_DRAFTS: WEEKLY_DRAFTS[pillar] = {}
        WEEKLY_DRAFTS[pillar]["draft"] = draft_text
        
        # Also generate image data immediately for quality
        await generate_image_background(pillar)
        
    except Exception as e: print(f"Error generating text for {pillar}: {e}")

async def generate_image_background(pillar: str):
    """Generates the image keyword and deterministic seed."""
    import hashlib
    seed_base = f"{datetime.datetime.now().strftime('%Y%m%d')}_{pillar}"
    seed = int(hashlib.md5(seed_base.encode()).hexdigest(), 16) % 1000000
    
    try:
        prompt = f"Based on the marketing topic '{pillar}', provide a 2-word keyword in <image_keyword> tags for a tech image."
        ai_response = await get_ai_response(prompt)
        import re
        kw_match = re.search(r'<image_keyword>(.*?)</image_keyword>', ai_response, re.DOTALL | re.IGNORECASE)
        keyword = kw_match.group(1).strip() if kw_match else "technology"
        
        if pillar not in WEEKLY_DRAFTS: WEEKLY_DRAFTS[pillar] = {}
        WEEKLY_DRAFTS[pillar]["seed"] = seed
        WEEKLY_DRAFTS[pillar]["keyword"] = keyword
        
    except Exception as e: print(f"Error generating image data for {pillar}: {e}")

async def run_weekly_generation():
    """Generates all drafts for the entire week in one go."""
    pillars = ["25k_promo", "security", "it_solutions", "cabling", "hr_services", "trending", "general"]
    print(f"🚀 Starting WEEKLY GENERATION for {len(pillars)} pillars...")
    for p in pillars:
        await generate_text_background(p)
    print("✅ Weekly generation complete.")

# --- CLIENT SAVING ---

@app.post("/api/admin/save_client")
async def save_client(request: SaveClientRequest):
    """Saves/updates a specific client configuration in clients.json."""
    try:
        current_configs = load_clients()
        current_configs[request.client_id] = request.config
        if save_clients(current_configs):
            return {"status": "success", "message": f"Configuration for {request.client_id} saved successfully."}
        else:
            raise HTTPException(status_code=500, detail="Failed to save configuration.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/admin/clients")
async def list_clients():
    """Returns all available client IDs and names."""
    configs = load_clients()
    return {"clients": [{"id": k, "name": v.get("business_name", v.get("name", k))} for k, v in configs.items()]}

@app.get("/api/admin/sync_leads")
async def sync_leads():
    """Fetches leads from Google Sheets (Two-way sync)."""
    if not LEAD_SHEET_URL:
        return {"threads": [], "error": "Lead Sheet URL not set."}
    
    try:
        # We call the Apps Script with ?action=read
        response = session.get(f"{LEAD_SHEET_URL}?action=read", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {"threads": data.get("leads", []), "status": "success"}
        else:
            return {"threads": [], "error": f"Sheets API returned {response.status_code}"}
    except Exception as e:
        print(f"Sync error: {e}")
        return {"threads": [], "error": str(e)}

# --- CHAT APIS ---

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
        
        # Prioritize stable and fast models
        potential_models = [
            'models/gemini-2.0-flash',
            'models/gemini-2.0-flash-lite',
            'models/gemini-1.5-flash-8b',
            'models/gemini-1.5-flash',
            'models/gemini-flash-latest'
        ]
        
        last_error = None
        response = None
        used_model = None

        if request.client_id == "admin":
            dynamic_prompt = "You are the SETHCON Digital Receptionist AI. You are talking directly to your creators: Jason, Sir Ram, and Mam Kristine in the Admin Portal. They are non-technical experts. When asked to write or rewrite Facebook marketing posts, follow these rules STICKLY:\n1. Provide a friendly, professional greeting to Jason, Sir Ram, and Mam Kristine.\n2. Internally use <draft>...</draft> tags for the post content, <image_keyword>...</image_keyword> for the keyword, and <image_prompt>...</image_prompt> for the DALL-E prompt.\n3. DO NOT mention these technical tags (like <draft> or <image_prompt>) in your visible message to them. Just say 'I have updated the draft for you' or similar.\n4. Be helpful, concise, and focused on marketing success."
        else:
            dynamic_prompt = get_system_prompt(request.client_id)
        
        reply = ""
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
                
                if response:
                    used_model = model_name
                    print(f"DEBUG: SUCCESS with model {used_model}")
                    break
            except Exception as e:
                last_error = str(e)
                print(f"DEBUG: Model {model_name} failed: {last_error}")
                if "429" in last_error or "quota" in last_error.lower():
                    print("⚠️ WEB CHAT QUOTA HIT: Switching to Groq...")
                    break
                continue
        
        # --- GROQ FALLBACK FOR WEB UI ---
        if not response and groq_client:
            try:
                print(f"🚀 WEB GROQ FALLBACK: Try multiple Groq models for redundancy")
                groq_models = ["llama-3.3-70b-versatile", "llama-3.1-70b-versatile"]
                groq_success = False
                
                for g_model in groq_models:
                    try:
                        print(f"DEBUG: Trying Groq model {g_model}...")
                        completion = groq_client.chat.completions.create(
                            model=g_model,
                            messages=[
                                {"role": "system", "content": dynamic_prompt},
                                *[{"role": "assistant" if str(h.get("role", "")).lower() == "model" else "user", "content": h.get("content", "")} for h in request.history],
                                {"role": "user", "content": request.message}
                            ],
                            temperature=0.7,
                            max_tokens=1024
                        )
                        reply = completion.choices[0].message.content
                        if reply:
                            print(f"SUCCESS: Groq replied using {g_model}")
                            groq_success = True
                            break
                    except Exception as me:
                        print(f"DEBUG: Groq model {g_model} failed: {me}")
                        last_error = f"Groq ({g_model}) Error: {str(me)}"
                
                if not groq_success:
                    raise Exception("All Groq models failed.")

            except Exception as groq_err:
                print(f"ERROR: Groq fallback completely failed: {groq_err}")
                last_error = f"Gemini Error: {last_error} | Groq Error: {str(groq_err)}"

        if not response and not reply:
            print("CRITICAL: All models and fallback failed for Web UI.")
            error_msg = f"All AI providers failed. Gemini: {last_error}"
            if "groq" in str(last_error).lower():
                error_msg = f"Dual AI failure. {last_error}"
            
            if "429" in str(last_error):
                return {"reply": "⚠️ AI QUOTA EXHAUSTED: Please wait a few minutes or upgrade your Gemini plan.", "error": last_error}
            
            return {"reply": f"⚠️ AI ERROR: All providers failed.", "error": last_error}

        # Robust text extraction
        try:
            if response:
                print(f"DEBUG: Extracting text from Gemini response...")
                if response.candidates:
                    candidate = response.candidates[0]
                    if candidate.content and candidate.content.parts:
                        reply = candidate.content.parts[0].text
                    else:
                        print(f"DEBUG: Candidate has no parts. Finish reason: {candidate.finish_reason}")
                
                if not reply:
                    # Fallback to .text property
                    reply = response.text
            else:
                print(f"DEBUG: Using response from Groq (reply already set)")
        except ValueError as ve:
            print(f"DEBUG: Safety block or Value Error: {str(ve)}")
            print(f"Prompt Feedback: {response.prompt_feedback}")
            reply = "I'm sorry, I cannot respond to that message for safety reasons."
        except Exception as ee:
            print(f"DEBUG: Unexpected error in extraction: {str(ee)}")
            reply = "I'm sorry, I encountered an internal error processing the AI response."
            
        if not reply or reply.strip() == "":
            reply = "I'm here, but I couldn't generate a clear answer. Could you rephrase your question?"

        # Strip internal JSON blocks before sending to user
        import re
        clean_reply = re.sub(r'<!--.*?-->', '', reply, flags=re.DOTALL).strip()
        
        # --- NEW: TRIGGER ADMIN NOTIFICATION ON HOT LEADS ---
        if '"status": "HOT"' in reply:
            try:
                # Extract payload for email
                json_match = re.search(r'<!--(.*?)-->', reply, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group(1).strip())
                    payload = data.get("payload", {})
                    background_tasks.add_task(
                        send_admin_notification, 
                        payload.get("client_name", "Unknown"),
                        "HOT",
                        request.message,
                        payload.get("service_category", "General")
                    )
            except Exception as ne:
                print(f"Notification Trigger Error: {ne}")

        # Admin Auto-Sync Drafts
        if request.client_id == "admin":
            if "<draft>" in clean_reply.lower():
                draft_match = re.search(r'<draft>(.*?)</draft>', reply, re.DOTALL | re.IGNORECASE)
                if draft_match:
                    globals()["CURRENT_DRAFT"] = draft_match.group(1).strip()
            
            if "<image_keyword>" in clean_reply.lower():
                keyword_match = re.search(r'<image_keyword>(.*?)</image_keyword>', reply, re.DOTALL | re.IGNORECASE)
                if keyword_match:
                    globals()["CURRENT_IMAGE_KEYWORD"] = keyword_match.group(1).strip()
            
            if "<image_prompt>" in clean_reply.lower():
                prompt_match = re.search(r'<image_prompt>(.*?)</image_prompt>', reply, re.DOTALL | re.IGNORECASE)
                if prompt_match:
                    globals()["CURRENT_IMAGE_PROMPT"] = prompt_match.group(1).strip()

            # Clean up the reply for the chat UI
            clean_reply = re.sub(r'<draft>.*?</draft>', '\n\n*(Draft updated!)*', clean_reply, flags=re.DOTALL | re.IGNORECASE).strip()
            clean_reply = re.sub(r'<image_keyword>.*?</image_keyword>', '', clean_reply, flags=re.DOTALL | re.IGNORECASE).strip()
            clean_reply = re.sub(r'<image_prompt>.*?</image_prompt>', '', clean_reply, flags=re.DOTALL | re.IGNORECASE).strip()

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
        
        print(f"Reply success. Length: {len(clean_reply)}")
        return {"reply": clean_reply}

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
async def messenger_webhook(request: Request, background_tasks: BackgroundTasks):
    """Handles messages and postbacks sent to the Facebook Page."""
    global LAST_EVENT_TIME
    LAST_EVENT_TIME = time.time()
    try:
        body_raw = await request.body()
        decoded_body = body_raw.decode('utf-8')
        print(f"DEBUG Webhook Raw: {decoded_body}")
        
        import json
        data = json.loads(decoded_body)
        print(f"DEBUG: Webhook Object Type: {data.get('object')}")
        
        if data.get("object") == "page":
            entries = data.get("entry", [])
            print(f"DEBUG: Processing {len(entries)} entries...")
            for entry in entries:
                # Store Page ID for internal filtering (Sethcon Page ID: 111141923698627)
                page_id = entry.get("id")
                
                # 1. Process standard messaging (Inbox events)
                messaging = entry.get("messaging", [])
                if messaging:
                    print(f"DEBUG: Found {len(messaging)} messaging events.")
                    for messaging_event in messaging:
                        sender_id = messaging_event["sender"]["id"]
                        # Filter out our own page messages
                        if str(sender_id) == str(page_id): continue
                        # Await processing synchronously to prevent Vercel from killing the task
                        await process_messenger_event(sender_id, messaging_event)
                
                # 2. Process feed engagement (Comments on posts)
                changes = entry.get("changes", [])
                if changes:
                    print(f"DEBUG: Found {len(changes)} changes in feed/other.")
                    for change in changes:
                        field = change.get("field")
                        value = change.get("value", {})
                        
                        # Capture ALL feed events for the Live Monitor
                        if field == "feed":
                            item = value.get("item")
                            verb = value.get("verb")
                            sender_name = value.get("from", {}).get("name", "Someone")
                            
                            # Add to Live Monitor list
                            event_data = {
                                "id": f"{item}_{int(time.time())}",
                                "type": item,
                                "verb": verb,
                                "sender": sender_name,
                                "sender_id": value.get("from", {}).get("id"), # Store for replies
                                "message": value.get("message", ""),
                                "timestamp": int(time.time()),
                                "reaction_type": value.get("reaction_type")
                            }
                            
                            # PERSISTENCE: Log ALL comment/engagement events to Google Sheets too!
                            # This ensures they don't disappear when Vercel reboots.
                            if item == "comment" and verb == "add":
                                log_lead_to_sheets({
                                    "timestamp": datetime.datetime.now().isoformat(),
                                    "client_name": sender_name,
                                    "contact_info": f"FB_ID: {event_data['sender_id']}",
                                    "website_url": f"Post: {value.get('post_id')}",
                                    "service_category": "COMMENT_ENGAGEMENT",
                                    "requirement": event_data['message'],
                                    "status": "HOT" # Comments are usually hot leads
                                })

                            if 'LIVE_EVENTS' not in globals(): globals()['LIVE_EVENTS'] = []
                            globals()['LIVE_EVENTS'].insert(0, event_data)
                            globals()['LIVE_EVENTS'] = globals()['LIVE_EVENTS'][:MAX_LIVE_EVENTS]
                            
                            print(f"DEBUG Feed: Event {item} {verb} by {sender_name} (ID: {event_data['sender_id']}) processed.")

                            # Specific logic for Auto-Replies (Comments only)
                            if item == "comment" and verb == "add":
                                print(f"DEBUG: Successfully identified a New Comment event!")
                                await process_facebook_comment(value)
                            
            return Response(content="EVENT_RECEIVED", status_code=200)
        else:
            print(f"DEBUG: Webhook object is not page: {data.get('object')}")
            return Response(status_code=404)
    except Exception as e:
        import traceback
        error_msg = f"CRITICAL ERROR in webhook: {str(e)}"
        print(error_msg)
        print(traceback.format_exc())
        return Response(content=error_msg, status_code=500)

async def get_fb_user_name(sender_id: str):
    """Fetches the user's first name from Facebook Graph API."""
    if sender_id in USER_PROFILES:
        return USER_PROFILES[sender_id].get("first_name", "there")
    
    try:
        url = f"https://graph.facebook.com/v19.0/{sender_id}?fields=first_name&access_token={fb_page_access_token}"
        res = session.get(url, timeout=5)
        if res.status_code == 200:
            data = res.json()
            USER_PROFILES[sender_id] = data
            return data.get("first_name", "there")
    except Exception as e:
        print(f"DEBUG: Could not fetch FB name for {sender_id}: {e}")
    return "there"

async def check_hot_intent(text: str):
    """Scans text for high-value buyer intent keywords."""
    hot_keywords = ["PRICE", "COST", "HM", "₱", "MAGKANO", "BUY", "ORDER", "READY", "MEETING", "QUOTE", "QUOTATION", "INTERESTED", "AVAIL", "CALL", "NUMBER", "CELLPHONE", "LOCATION"]
    text_upper = text.upper()
    return any(word in text_upper for word in hot_keywords)

async def notify_admin_high_priority(message: str, background_tasks: BackgroundTasks = None):
    """Sends a priority alert to the Marketing Group ID (Admin) and triggers emails."""
    admin_id = os.environ.get("MARKETING_GROUP_ID", "26113383558323577")
    
    # 1. MESSENGER NOTIFICATION
    if admin_id:
        try:
            send_messenger_message(admin_id, f"🚨 **RECEPTIONIST PRIORITY ALERT** 🚨\n\n{message}")
        except Exception as e:
            print(f"ERROR: Failed to notify admin via Messenger: {e}")
            
    # 2. EMAIL NOTIFICATION (New)
    if background_tasks:
        background_tasks.add_task(send_admin_notification, "Messenger Lead", "HOT", message, "Messenger Inquiry")
    else:
        # Fallback if background_tasks not provided (sync)
        import threading
        threading.Thread(target=send_admin_notification, args=("Messenger Lead", "HOT", message, "Messenger Inquiry")).start()

async def process_messenger_event(sender_id: str, messaging_event: dict):
    """Heavy background task for AI processing and sending replies."""
    global MARKETING_GROUP_ID, CURRENT_DRAFT
    try:
        # Prevent self-loop if Admin is messaging the bot
        if 'MARKETING_GROUP_ID' not in globals():
            globals()['MARKETING_GROUP_ID'] = os.environ.get("MARKETING_GROUP_ID")
            
        # Handle standard messages
        if messaging_event.get("message"):
            message_text = messaging_event["message"].get("text", "")
            
            # --- HOT LEAD DETECTION ---
            if message_text and await check_hot_intent(message_text):
                user_name = await get_fb_user_name(sender_id)
                # We need to pass the background_tasks from the top level if possible, 
                # but standard notify is fine for now as it uses threads fallback.
                await notify_admin_high_priority(f"HOT LEAD detected! 🔥\nUser: {user_name}\nMessage: \"{message_text}\"\n\nGo to Admin Hub to take over!")
            
            # Special handling for stickers or the "Like" button (thumbs up)
            if not message_text:
                if messaging_event["message"].get("sticker_id"):
                    print(f"DEBUG: User sent sticker ({messaging_event['message']['sticker_id']})")
                    message_text = "[Thumbs up/Like Sticker]" # Treat as positive signal
                else:
                    print(f"DEBUG: User sent non-text message without sticker ID")
                    message_text = "Hello!" # Fallback to trigger a greeting

            if message_text:
                print(f"DEBUG: User message: {message_text}")
                
                # --- OUTBOUND MARKETING WORKFLOW COMMANDS ---
                if message_text.lower() == "/set_marketing_group":
                    globals()['MARKETING_GROUP_ID'] = sender_id
                    send_messenger_message(sender_id, f"✅ Marketing Group ID locked!\n\nTo make the daily alarm permanent, copy this exact ID and save it as an Environment Variable in Vercel:\n\nName: MARKETING_GROUP_ID\nValue: {sender_id}")
                    return
                
                if message_text.lower().startswith("/draft_post"):
                    globals()['MARKETING_GROUP_ID'] = sender_id # Auto-lock if they use the draft command
                    topic = message_text.replace("/draft_post", "").strip()
                    if not topic:
                        topic = "SETHCON's ₱25,000 AI Business Agent for 24/7 Lead Capture"
                    
                    prompt = f"Write a professional, high-converting Facebook post for SETHCON Technologies Corp. about: {topic}. Include emojis, a call to action asking them to message us, and hashtags like #SETHCON #AI #Automation. Return ONLY the post content, no extra talk."
                    draft = await get_ai_response(prompt)
                    globals()['CURRENT_DRAFT'] = draft
                    
                    send_messenger_message(sender_id, f"📝 **NEW DRAFT for Approval:**\n\n{draft}\n\n👉 Reply with 'Approve' to publish instantly, or type your requested changes (e.g., 'Make it shorter').")
                    return
                
                # If we are in the Marketing Group and they are giving feedback or approving
                if str(sender_id) == "26113383558323577" and globals().get('CURRENT_DRAFT'):
                    if message_text.lower() in ["approve", "approve.", '"approve"']:
                        send_messenger_message(sender_id, "🚀 Publishing to Sethcon Facebook Page timeline now...")
                        success = publish_to_facebook_page(globals()['CURRENT_DRAFT'])
                        if success:
                            send_messenger_message(sender_id, "✅ Published successfully!")
                            globals()['CURRENT_DRAFT'] = None # Clear draft
                        else:
                            send_messenger_message(sender_id, "❌ Failed to publish. Check Vercel logs for Facebook Graph API errors.")
                        return
                    else:
                        # Treat it as feedback to revise the draft
                        send_messenger_message(sender_id, "✍️ Revising draft based on your feedback...")
                        revision_prompt = f"Here is our current draft for a Facebook post:\n\n{globals()['CURRENT_DRAFT']}\n\nThe team provided this feedback: '{message_text}'. Rewrite the draft applying this feedback. Return ONLY the new post content."
                        new_draft = await get_ai_response(revision_prompt)
                        globals()['CURRENT_DRAFT'] = new_draft
                        send_messenger_message(sender_id, f"📝 **REVISED DRAFT:**\n\n{new_draft}\n\n👉 Reply 'Approve' or ask for more changes.")
                        return

                # --- STANDARD INBOUND LOGIC ---
                # COMMAND: Clear history if user says "/reset"
                if message_text.lower() == "/reset":
                    MESSENGER_HISTORY[sender_id] = []
                    send_messenger_message(sender_id, "Memory cleared! How can I help you today?")
                    return

                # Retrieve or initialize history for this sender
                history = MESSENGER_HISTORY.get(sender_id, [])
                
                # Fetch user name for personalized context
                user_name = await get_fb_user_name(sender_id)
                
                # Note: Messenger currently defaults to 'default' client
                dynamic_prompt = get_system_prompt("default")
                
                # Append current user context info to the prompt for this specific turn
                turn_prompt = f"USER CONTEXT: You are chatting with {user_name} on Facebook Messenger.\n\nMESSAGE: {message_text}"
                
                ai_reply = await get_ai_response(turn_prompt, history, dynamic_prompt)
                print(f"DEBUG: AI Reply generated (first 50 chars): {ai_reply[:50]}...")
                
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
                        print(f"Failed to extract/log lead error: {e}")
                # Strip internal JSON blocks before sending to user
                import re
                clean_reply = re.sub(r'<!--.*?-->', '', ai_reply, flags=re.DOTALL).strip()
                send_messenger_message(sender_id, clean_reply)
                
                # --- NEW: TRIGGER ADMIN NOTIFICATION ON HOT LEADS FROM MESSENGER ---
                if '"status": "HOT"' in ai_reply:
                    try:
                        json_match = re.search(r'<!--(.*?)-->', ai_reply, re.DOTALL)
                        if json_match:
                            data = json.loads(json_match.group(1).strip())
                            payload = data.get("payload", {})
                            # Note: background_tasks is available in the FastAPI endpoints but we might need 
                            # to handle it carefully in this sync helper. 
                            # However, process_messenger_event is called from webhook which has background_tasks.
                            # We'll pass it if needed, or just run it. 
                            # Actually, webhook passes background_tasks to its helpers.
                            # I will define it to accept background_tasks if it doesn't already.
                            pass # We will handle logic in the webhook call or passing background_tasks
                    except Exception as ne:
                        print(f"Messenger Notification Trigger Error: {ne}")
        
        # Handle postbacks
        elif messaging_event.get("postback"):
            payload = messaging_event["postback"].get("payload")
            if payload:
                print(f"DEBUG: User sent postback: {payload}")
                user_name = await get_fb_user_name(sender_id)
                history = MESSENGER_HISTORY.get(sender_id, [])
                dynamic_prompt = get_system_prompt("default")
                
                turn_prompt = f"USER CONTEXT: You are chatting with {user_name} on Facebook Messenger. They clicked a button with the following payload.\n\nPAYLOAD: {payload}"
                ai_reply = await get_ai_response(turn_prompt, history, dynamic_prompt)
                
                # Update history for postbacks too
                history.append({"role": "user", "content": f"[Clicked Button: {payload}]"})
                history.append({"role": "model", "content": ai_reply})
                MESSENGER_HISTORY[sender_id] = history[-MAX_HISTORY*2:]
                
                import re
                clean_reply = re.sub(r'<!--.*?-->', '', ai_reply, flags=re.DOTALL).strip()
                send_messenger_message(sender_id, clean_reply)
    except Exception as e:
        import traceback
        print(f"ERROR in process_messenger_event: {str(e)}")
        print(traceback.format_exc())

async def process_facebook_comment(value: dict):
    """Heavy background task for AI processing of public Facebook comments."""
    try:
        comment_id = value.get("comment_id") or value.get("id")
        post_id = value.get("post_id")
        sender_id = value.get("from", {}).get("id")
        sender_name = value.get("from", {}).get("name", "there")
        message_text = value.get("message", "")
        
        print(f"DEBUG AI: Processing comment '{message_text}' from {sender_name} (ID: {sender_id})")
        
        # Prevent replying to our own page's comments! (Sethcon Page ID: 111141923698627)
        if str(sender_id) == "111141923698627":
            print("DEBUG: Ignored our own comment.")
            return
            
        print(f"DEBUG: Executing Auto-Reply for comment from {sender_name} on {post_id}")
        
        # 1. AI Public Reply
        public_prompt = f"A user named {sender_name} just commented '{message_text}' on our SETHCON Facebook post. Write a VERY short, friendly, and professional public reply (max 1 sentence) acknowledging their comment and telling them you just sent them a private message with more details. Use emojis."
        public_reply = await get_ai_response(public_prompt)
        
        import re
        public_reply = re.sub(r'<!--.*?-->', '', public_reply, flags=re.DOTALL).strip()
        print(f"DEBUG AI: Public Reply after cleaning: '{public_reply}'")
        
        # 2. AI Private Message (Inbox)
        private_prompt = f"A user named {sender_name} just commented '{message_text}' on our SETHCON Facebook post. You are the Digital Receptionist. Slide into their DMs to establish a consultative greeting. Reiterate our 24/7 AI or Security operations, and ask for their specific business needs to start the Receptionist Protocol. Max 2-3 short sentences. Be incredibly professional but conversational."
        private_reply = await get_ai_response(private_prompt)
        private_reply = re.sub(r'<!--.*?-->', '', private_reply, flags=re.DOTALL).strip()
        print(f"DEBUG AI: Private Reply after cleaning: '{private_reply}'")

        # Send Public Reply via Graph API
        reply_url = f"https://graph.facebook.com/v19.0/{comment_id}/comments"
        reply_payload = {
            "message": public_reply,
            "access_token": fb_page_access_token
        }
        print(f"DEBUG FB: Sending public reply to {reply_url}")
        res_public = session.post(reply_url, data=reply_payload)
        print(f"DEBUG FB: Public Reply Status: {res_public.status_code} - Response: {res_public.text}")
        
        # Send Private Lead Trigger via Graph API
        pm_url = f"https://graph.facebook.com/v19.0/me/messages?access_token={fb_page_access_token}"
        pm_payload = {
            "recipient": {"comment_id": comment_id},
            "message": {"text": private_reply}
        }
        print(f"DEBUG FB: Sending private message to {pm_url}")
        res_private = session.post(pm_url, json=pm_payload)
        print(f"DEBUG FB: Private Message Status: {res_private.status_code} - Response: {res_private.text}")
        
    except Exception as e:
        import traceback
        print(f"ERROR in process_facebook_comment: {str(e)}")
        print(traceback.format_exc())

def publish_to_facebook_page(post_text: str, image_url: str = None):
    """Publishes a post (text or photo) directly to the Sethcon Facebook Page Timeline."""
    try:
        page_id = "111141923698627" # Sethcon technologies
        
        if image_url:
            # Check if it's a base64 data URI
            if image_url.startswith("data:"):
                import base64
                import io
                # Extract the base64 part
                try:
                    format, imgstr = image_url.split(';base64,')
                    image_data = base64.b64decode(imgstr)
                    
                    # Post as a Photo using the 'source' parameter (file upload)
                    url = f"https://graph.facebook.com/v19.0/{page_id}/photos"
                    files = {
                        'source': ('image.jpg', io.BytesIO(image_data), 'image/jpeg')
                    }
                    payload = {
                        "caption": post_text,
                        "access_token": fb_page_access_token
                    }
                    res = session.post(url, data=payload, files=files)
                except Exception as b64e:
                    print(f"ERROR: Failed to decode base64 image: {b64e}")
                    return False
            else:
                # Standard PUBLIC URL post
                url = f"https://graph.facebook.com/v19.0/{page_id}/photos"
                payload = {
                    "url": image_url,
                    "caption": post_text,
                    "access_token": fb_page_access_token
                }
                res = session.post(url, data=payload)
        else:
            # Post as a standard Feed status (text only)
            url = f"https://graph.facebook.com/v19.0/{page_id}/feed"
            payload = {
                "message": post_text,
                "access_token": fb_page_access_token
            }
            res = session.post(url, data=payload)
        
        print(f"DEBUG: FB Publish Response: {res.text}")
        res.raise_for_status()
        return True
    except Exception as e:
        print(f"Error publishing to Facebook timeline: {e}")
        return False

async def get_ai_response(user_message: str, history: list = [], system_instruction: str = ""):
    """Helper to get a response from Gemini with multi-model fallback and quota detection."""
    if not api_key:
        print("DEBUG: get_ai_response failed: API KEY missing")
        return "⚠️ System error: GEMINI_API_KEY is missing in Vercel."

    # Fallback to a basic prompt if none provided
    if not system_instruction:
        system_instruction = get_system_prompt("default")

    # Balanced model list: Priority to faster models 2.0 and 8B for better UX
    potential_models = [
        'models/gemini-2.0-flash',
        'models/gemini-1.5-flash-8b',
        'models/gemini-1.5-flash',
        'models/gemini-2.0-flash-lite-preview-02-05',
        'models/gemini-flash-latest'
    ]

    last_error = ""
    genai.configure(api_key=api_key.strip(), transport='rest')

    for model_name in potential_models:
        try:
            print(f"DEBUG: Attempting {model_name}...")
            model = genai.GenerativeModel(model_name, system_instruction=system_instruction)
            
            # Format history
            formatted_history = []
            for h in history:
                role = "model" if h.get("role") == "model" else "user"
                content = h.get("content", "")
                if content:
                    formatted_history.append({"role": role, "parts": [{"text": content}]})
            
            chat_session = model.start_chat(history=formatted_history)
            response = chat_session.send_message(user_message)
            
            if response and response.text:
                return response.text
                
        except Exception as e:
            last_error = str(e)
            print(f"DEBUG: Model {model_name} failed: {last_error}")
            # If it's a 429 Quota error, break and try Groq immediately if available
            if "429" in last_error or "quota" in last_error.lower():
                print("⚠️ GEMINI QUOTA HIT: Switching to Groq...")
                break
            continue

    # --- GROQ FALLBACK TRIGGER (Tier 1: 70B Model) ---
    if groq_client:
        try:
            print("🚀 GROQ FALLBACK (TIER 1): Using Llama-3.3-70b...")
            completion = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": system_instruction},
                    *[{"role": "assistant" if str(h.get("role", "")).lower() == "model" else "user", "content": h.get("content", "")} for h in history],
                    {"role": "user", "content": user_message}
                ],
                max_tokens=600,
                temperature=0.7
            )
            return completion.choices[0].message.content
        except Exception as groq_err:
            print(f"WARNING: Groq Tier 1 failed. Trying Tier 2 (8B)... Error: {groq_err}")
            try:
                # TIER 2: Faster, smaller model with higher rate limits
                print("🚀 GROQ FALLBACK (TIER 2): Using Llama-3.1-8b...")
                completion = groq_client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role": "system", "content": system_instruction},
                        *[{"role": "assistant" if str(h.get("role", "")).lower() == "model" else "user", "content": h.get("content", "")} for h in history],
                        {"role": "user", "content": user_message}
                    ],
                    max_tokens=600,
                    temperature=0.7
                )
                return completion.choices[0].message.content
            except Exception as tier2_err:
                print(f"ERROR: Groq Tier 2 also failed: {tier2_err}")
                last_error = f"Gemini/Groq70B Error: {last_error} | Groq8B Error: {str(tier2_err)}"

    print(f"CRITICAL: All AI providers (Tier 1, 2, 3) failed: {last_error}")

    # Return a Professional "Busy" message instead of a technical error
    return "🤖 I am currently handling a high volume of technical inquiries but I have received your message. Please give me a moment to process your request and our team will be with you shortly! ✨"

def send_messenger_message(recipient_id: str, message_text: str, messaging_type: str = "RESPONSE", tag: str = None):
    """Sends a message back to the user via Facebook Send API."""
    print(f"DEBUG: Attempting to send Messenger reply to {recipient_id}")
    url = "https://graph.facebook.com/v19.0/me/messages"
    headers = {
        "Authorization": f"Bearer {fb_page_access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_type": messaging_type,
        "recipient": {"id": recipient_id},
        "message": {"text": message_text}
    }
    if tag:
        payload["tag"] = tag

    try:
        response = session.post(url, headers=headers, json=payload)
        print(f"DEBUG: FB API status: {response.status_code}")
        print(f"DEBUG: FB API response: {response.text}")
        if response.status_code != 200:
            err_data = response.json().get("error", {})
            msg = err_data.get("message", "Unknown FB Error")
            print(f"CRITICAL: Messenger Send Failed: {msg}")
            # We raise so manual_reply catches it
            raise Exception(msg)
        return response.json()
    except Exception as e:
        print(f"Error sending message to Facebook: {e}")
        raise e

@app.get("/api/health")
async def health():
    return {
        "status": "ok", 
        "persona": "SETHCON AI Assistant",
        "build_id": BUILD_ID,
        "env_check": {
            "GEMINI_API_KEY": "SET" if os.getenv("GEMINI_API_KEY") else "MISSING",
            "GROQ_API_KEY": "SET" if (os.getenv("GROQ_API_KEY") or os.getenv("GROZ_API_KEY")) else "MISSING",
            "GROQ_INIT_STATUS": groq_init_status,
            "FB_PAGE_ACCESS_TOKEN": "SET" if os.getenv("FB_PAGE_ACCESS_TOKEN") else "MISSING",
            "FB_VERIFY_TOKEN": "SET" if os.getenv("FB_VERIFY_TOKEN") else "MISSING",
            "MARKETING_GROUP_ID": "SET" if os.getenv("MARKETING_GROUP_ID") else "MISSING"
        }
    }

# --- DAILY CRON ENDPOINT ---
@app.get("/api/cron/marketing")
async def daily_marketing_cron(background_tasks: BackgroundTasks):
    """Triggered daily by Vercel Cron to generate a post draft."""
    # Note: group_id is no longer strictly used for alerts, but we keep it for cron compatibility
    background_tasks.add_task(run_daily_marketing)
    return {"status": "cron_started", "message": "Today's theme is being generated."}

def get_day_theme():
    """Maps the current day of the week to a SETHCON marketing pillar."""
    day = datetime.datetime.now().strftime("%A")
    mapping = {
        "Monday": "25k_promo",    # AI & Innovation
        "Tuesday": "security",     # CCTV & Security
        "Wednesday": "it_solutions", # IT Solutions
        "Thursday": "cabling",     # Structured Cabling
        "Friday": "hr_services",   # HR & Staffing
        "Saturday": "trending",    # Trending Tech
        "Sunday": "general"        # Receptionist Excellence
    }
    return mapping.get(day, "25k_promo"), day

async def run_daily_marketing(group_id: str = None):
    """Background task to generate the theme of the day."""
    pillar, day_name = get_day_theme()
    await generate_text_background(pillar)
    print(f"DEBUG: Daily theme '{pillar}' for {day_name} refreshed.")
