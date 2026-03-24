---
description: Create a pro-grade Messenger Sales Representative with lead capture, multi-model fallback, and conversation memory.
---

# 🏆 SETHCON "Messenger Sales Rep Pro" Workflow

This is the high-performance blueprint for a 24/7 AI Sales Representative integrated with Facebook Messenger and Google Sheets.

## ✨ High-Fidelity Features
- **Triple Fallback Brain**: Automatically cycles through 5+ Gemini models (2.0 Flash, 1.5 Pro, etc.) to bypass rate limits.
- **Context memory**: Remembers the last 10 turns of conversation to prevent greeting loops.
- **Hidden Lead Capture**: Extracts JSON data to Google Sheets via "Hidden Signals" (Markdown comments).
- **Language Protocol**: Professional English-first greeting with reactive Tagalog/CDO Bisaya switching.

## 🚀 Setup Steps

### 1. Project Infrastructure
Clone the SETHCON Base or run:
```bash
npx -y create-vite-app@latest ./ --template react
pip install fastapi uvicorn google-generativeai python-dotenv requests
```

### 2. The "Sales Rep" Backend
Use the Pro Template: `.agent/workflows/templates/sales_rep_backend.py.txt`
This includes the logic for:
- `MESSENGER_HISTORY` (In-memory storage)
- `log_lead_to_sheets` (Webhook handling)
- `SYSTEM_PROMPT` (Sales-specific triage)

### 3. Google Sheets Integration
1. Use the code from `google_apps_script.js`.
2. Deploy as a Web App (Access: Anyone).
3. Set the `LEAD_SHEET_URL` environment variable.

### 4. Facebook/Vercel Deployment
Deploy to Vercel and set these ENV vars:
- `GEMINI_API_KEY`
- `FB_PAGE_ACCESS_TOKEN`
- `FB_VERIFY_TOKEN` (e.g., sethcon_ai_2024)
- `LEAD_SHEET_URL`

## 🧠 Why this works
This architecture solves the 3 biggest bot problems:
1. **Reliability**: Fallback models ensure a response even during API spikes.
2. **Professionalism**: Context memory feels like talking to a human, not a scripted machine.
3. **Actionability**: Leads aren't just chats; they are structured data in your spreadsheet.
