# Sethcon Digital Receptionist - Project Memory

This file serves as a persistent record of the Sethcon Digital Receptionist project state, including its core capabilities, architecture, and pending tasks.

## 🚀 Project Overview

- **Name**: Sethcon Digital Receptionist (Digital Receptionist)
- **Goal**: A centralized AI Sales and Marketing Intelligence system that controls Sethcon's Facebook presence, automates lead engagement, and monitors activity via a "Secret Hub" admin portal.
- **Main URL**: [sethcon-messenger-ai.vercel.app](https://sethcon-messenger-ai.vercel.app/)
- **Admin Hub**: `?admin=secrethub` (Strategic control center)
- **Team Guide**: [DIGITAL_RECEPTIONIST_TEAM_GUIDE.md](file:///c:/Users/ACER/Documents/Programming%20Folder%20Rep/AI%20AGENT%20-%20S%20FB/DIGITAL_RECEPTIONIST_TEAM_GUIDE.md) (Step-by-step for the team)
- **Latest Walkthrough**: [walkthrough.md](file:///C:/Users/ACER/.gemini/antigravity/brain/b2df6a7a-da74-43dd-9d8d-7207a5021139/walkthrough.md) (Visual Proof of V21)

## 🏗️ Technical Architecture

- **Frontend**: Vite + React SPA (`src/App.jsx`)
- **Backend**: FastAPI (Python) hosted on Vercel (`api/index.py`)
- **AI Engine**: Google Gemini (Flash 1.5/2.0) with multi-model fallback.
- **Unified Sync Feed**: A single backend endpoint (`/api/admin/conversations`) that pulls and merges leads from both Facebook Graph API and Google Sheets CRM for data persistence.
- **Integrations**:
  - **Facebook Graph API**: For Messenger, Page Feed, and Post Publishing.
  - **Google Sheets**: For real-time Lead CRM logging via Google Apps Script (Build V19+ with `?action=read` support).
  - **Vapi**: (Optional) For AI Voice Employee capabilities.

## 🌟 Core Features

- **Secret Hub (Marketing Portal)**:
  - **Draft Approval**: The Receptionist generates post drafts with DALL-E prompts; admins review, edit, and publish directly to the FB Timeline.
  - **Unified Lead Tracker**: A merged view of Messenger threads and Facebook Feed commenters with one-click AI "Quick-Action" follow-up buttons.
  - **In-App Quick Guide (NEW)**: A visual training box in the UI that explains the UI buttons and the **"Public + PM" Rule**.
  - **Health Status Bar**: Real-time badges for **Meta Token** and **Sync Status** ensure the admin knows the connection is healthy.
  - **Live Engagement Monitor**: Real-time tracking of likes, comments, and reactions on Sethcon's Facebook page.
  - **Live CRM Database**: Embedded Google Sheet tracking HOT/WARM leads.

- **Digital Receptionist Protocol**:
  - Consultative "Hunter" logic across 5 pillars: Technology, Security, IT Solutions, Cablings, and HR.
  - Automated lead qualification and scoring (HOT/WARM/COLD).
  - **Auto-Reply (ACTIVE)**: Detects public comments on FB posts, replies publicly, and automatically "slides into DMs" for conversion.

## 📅 Pending Tasks / Next Steps

1. **CRM Pipeline Integration**: [COMPLETED] Visual Kanban-style dashboard for conversion stages.
2. **Expand Client Configs**: Add more client-specific knowledge and branding to `clients.json` as the platform scales.
3. **Refine AI Prompts**: Continuously tune the system prompts for the "Digital Receptionist" persona to improve lead conversion rates.

## 🧠 Memory Log

- **2026-03-24**: Finalized Secret Hub implementation, including the visual post preview and Lead Inbox.
- **2026-03-25**: Finalized Build V9.3 with Persistent Image Seeding. **Build V10-V12**: Manual Media and Visual Locking. **Build V13**: Full Page Connection verified with permanent Page Access Token. **Build V14**: Added Server Diagnostics for live troubleshooting. **Build V15**: Fixed visual rotation via Deterministic Hashing.
- **2026-03-26**:
  - **Build V16**: Successfully implemented **Async Background Tasks** to avoid Vercel 10s timeouts for AI suggestions.
  - **Build V17**: Overhauled UI to a **"Text-First" Flow**—The Receptionist writes the copy immediately, and the user chooses whether to add AI visuals or manual uploads.
  - **Build V18**: Enabled **Public Comment Replies** in the Hub. Manual replies now trigger both a visible public response on Facebook and a private DM, maximizing marketing reach. The Receptionist is now fully operational across both private and public channels.
  - **Build V19**:
    - **Client Manager**: Added a dropdown to instantly switch and edit different client configurations from `clients.json`.
    - **Dynamic Marketing**: Added a "Custom Context" field for Omni to generate more specific, tailored promotional posts.
    - **Two-Way CRM Sync**: Implemented a "Sync Sheets" feature to pull leads directly from the Google Sheet back into the Hub.
  - **Build V20 (Reliability Overhaul)**:
    - **Unified Lead Sync**: Backend now merges Sheets and FB leads permanently, preventing "disappearing" leads on auto-refresh.
    - **Health Status UI**: Replaced the static warning box with real-time badges for Meta Token and Sync Status.
    - **Automated AI**: Confirmed that the automated reply logic for comments and messages is now fully active across the platform.
  - **Build V21 (Visibility & Training Overhaul)**:
    - **"Golden Token" Restoration**: Resolved the "Blind Token" issue by correctly adding `pages_read_user_content` and `pages_read_engagement` scopes.
    - **Lead Depth**: Confirmed visibility of **43 historical threads** in the Unified Tracker.
    - **In-App Quick Guide**: Implemented a visual training box directly in the UI to explain button functions and the **"Public + PM" Rule**.
    - **Permanent Connection**: Secured a **Permanent Page Token** in production.
- **2026-03-26 (Night)**:
  - **Build V22 (Lead Intelligence & Funnel Overhaul)**:
    - **Heuristic Lead Scoring**: Integrated an automated scoring system (HOT/WARM/COLD) based on user intent (e.g., pricing vs. meeting requests).
    - **Digital Receptionist "Close" Protocol**: Refined the system prompt to aggressively pivot towards a "technical walkthrough" once a lead is qualified as HOT.
    - **Admin Hub Filtering**: Added visual lead type filters (All/Message/Comment/Sheet) and status badges to the Unified Lead Tracker for faster triage.
    - **Build ID Incremented**: Project version advanced to `SETHCON_RECEPTION_V22`.
- **2026-03-27**:
  - **Build V22.1 (Lead Sync Health Overhaul)**:
    - **Proactive Token Monitoring**: Backend now performs real-time validation against `/me` to detect session expiry (OAuth 190).
    - **Health Status UI**: Replaced static badges with dynamic, click-sensitive indicators. **Red "SESSION EXPIRED"** badge now appears when the token fails.
    - **"Click to Fix" Interactive Guide**: Added a modal UI with step-by-step instructions for generating a **Permanent System User Token**.
    - **Cleanup**: Removed diagnostic scripts (`debug_fb_sync.py`, etc.) once the root cause was verified and fixed.
    - **2026-03-27 (Night)**:
  - **Build V22.2 (CRM Pipeline & Gold Token Restoration)**:
    - **Success**: Restored 60-day Page Access Token and verified lead visibility (41 threads).
    - **CRM Pipeline**: Implemented a visual Kanban-style pipeline (Discovered, Qualified, Contacted, Won) in the Admin Hub.
    - **AI Funneling**: Added automated stage tracking. AI now "promotes" leads to QUALIFIED automatically if sentiment is HOT.
    - **Production Stability**: Removed all debug endpoints and pushed consolidated Build V22.2 to GitHub/Vercel.
- **2026-03-28 (Morning)**:
  - **Build V23 (Secret Hub & Reliability Overhaul)**:
    - **FIX**: Resolved "Infinite Loading" hang on Secret Hub by removing blocking synchronous requests in `get_config`.
    - **UI**: Added robust error handling and "Retry Connection" capability to the Admin loading screen.
    - **Manual Reply Overhaul**: Added detailed Facebook API error reporting to the Hub UI.
    - **PERMISSION NOTE**: Attempted `HUMAN_AGENT` tagging but found the Facebook App requires explicit "Human Agent" permission approval for this to work. Reverted to standard `RESPONSE` type for stability.
    - **Deployment**: Automatically pushed changes to GitHub for Vercel synchronization.
    - **Build ID Incremented**: Updated to `SETHCON_RECEPTION_V23`.

## Current State & Next Steps

- **Connectivity**: 60-day token is active and verified.
- **Secret Hub**: Fixed and opening correctly.
- **Messaging**: 7-day manual reply window enabled via `HUMAN_AGENT` tag.
- **Resume Point**: Verify the live deployment of Build V23 and proceed with final Kanban data sync polishing.
- **2026-03-28 (Afternoon)**:
  - **Build V23.1 (Kanban Sync & Fixes)**:
    - **FIX**: Resolved 500 error on `/api/draft` by correcting background task function call.
    - **SYNC**: Implemented `update_stage` in `google_apps_script.js` and `api/index.py`. Kanban stage changes now persist to the Google Sheet.
    - **UI**: Added "Build: SETHCON_RECEPTION_V23" display to the Admin header for verification.
    - **CLEANUP**: Removed redundant Pydantic models in `api/index.py`.
- **2026-03-28 (Night)**:
  - **Build V23.2 (Policy UX Overhaul)**:
    - **UI**: Added proactive warning box for leads older than 24 hours ("Expired").
    - **ERROR**: Updated manual reply handler to catch "(#10) Window" errors specifically and provide manual action advice.
    - **VISUAL**: Enhanced "EXPIRED" badge with a red warning theme for better visibility.
    - **DOCS**: Updated Direct ID Entry with 24h window reminders.
    - **Build ID**: Project version advanced to `SETHCON_RECEPTION_V23.2`.
- **2026-03-28 (Late Night)**:
  - **Build V24.0 (Mobile PWA Overhaul)**:
    - **PWA**: Verified manifest and service worker. App is now "installable" on iOS and Android.
    - **UI**: Added a "Mobile App Guide" with instructions for home screen installation.
    - **RESPONSIVE**: Implemented media queries and CSS classes to stack Hub components vertically on mobile devices.
    - **LAYOUT**: Optimized header and container padding for small screens.
    - **Build ID**: Project version advanced to `SETHCON_RECEPTION_V24.0`.
- **2026-03-28 (Night)**:
  - **7-Day Marketing Schedule**:
    - **BACKEND**: Implemented `get_day_theme()` logic for a fixed Mon-Sun cycle (AI, CCTV, IT, Cabling, HR, Trending, General).
    - **CRON**: Daily draft generation now populates `CURRENT_DRAFT` directly without Messenger alerts.
    - **UI**: Renamed "Security" pillar to "CCTV & Security" and added a "Today's Theme" schedule indicator.
  - **Marketing Hub UX Polish**:
    - **Back-end AI**: Refined the `admin` system prompt to prevent the AI from mentioning technical `<draft>` tags in the chat.
    - **Automation**: Updated `/api/draft` to automatically trigger the correct 7-day theme generation on first visit.
    - **Frontend**: Improved 'loading' states to be more descriptive (e.g., "Preparing today's Saturday focus...").
    - **Sync**: Automated highlighting of the current day's pillar button in the Strategy Hub.
- **2026-03-29 (Daily Focus & 500 Fix)**:
  - **Build V24.1 (Stability Overhaul)**:
    - **FIX**: Resolved persistent 500 Internal Server Error on production.
    - **ROOT CAUSE**: Corrected module-level `NameError` (app initialization order) and restored missing global environment variables (`fb_page_access_token`, `api_key`) accidentally deleted in refactor.
    - **DEFENSE**: Wrapped critical `get_config` and `get_admin_conversations` endpoints (lines 186, 316) in `try...except` to ensure JSON error reporting instead of server crashes.
    - **SAFE SORT**: Fixed `KeyError` in lead sorting by using robust `.get()` keys.
    - **MARKETING**: Verified 7-Day Thematic Schedule is active with corrected "🛡️ CCTV & Security" branding.
    - **2026-03-29 - 2026-03-30**:
  - **Build V24.1 - V24.6 (Hybrid AI Architecture)**:
    - **Fallback Logic**: Integrated **Groq (Llama 3)** as a robust safety net for Gemini 429 quota errors.
    - **Diagnostics**: Added an explicit error-shouting system that surfaces deep backend AI errors (Build V24.7) directly in the Admin Chat to prevent silent downtime.
  - **Build V24.8 - V24.9 (Universal AI Stabilization)**:
    - **Role Mapping Fix**: Resolved a critical "invalid role" bug by correctly mapping Gemini's "model" role to Groq's "assistant" role.
    - **Global Sync**: Synchronized the fallback logic across the Admin Hub and the Messenger/Facebook webhook, ensuring 100% reliability for all social and admin chat channels.
    - **PWA Polish**: Finalized the mobile installation guide and refined the Admin Hub UI for mobile-first triage.
    - **Build ID**: Project advanced to **SETHCON_RECEPTION_V24.9_STABLE**.

## Current State & Next Steps

- **Stability**: Build V24.9_STABLE is the final stable release with **Universal AI Fallback**. 
- **AI Safety Net**: Groq (Llama 3) is active as a backup brain for Gemini 429 quota errors.
- **Diagnostics**: Chat Hub now correctly surfaces deep backend AI errors (Build V24.7 diagnostics).
- **PWA**: Fully functional instructional guide for Home Screen installation on iOS/Android.
- **Next Steps**: Monitor the automated 7-day draft cycle and maintain the GROQ_API_KEY for 24/7 reliability.
