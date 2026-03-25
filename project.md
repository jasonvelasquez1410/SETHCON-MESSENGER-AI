# Sethcon Omni AI - Project Memory

This file serves as a persistent record of the Sethcon Omni AI project state, including its core capabilities, architecture, and pending tasks.

## 🚀 Project Overview

- **Name**: Sethcon Omni AI (Omni-Hunter)
- **Goal**: A centralized AI Sales and Marketing Intelligence system that controls Sethcon's Facebook presence, automates lead engagement, and monitors activity via a "Secret Hub" admin portal.
- **Main URL**: [sethcon-messenger-ai.vercel.app](https://sethcon-messenger-ai.vercel.app/)
- **Admin Hub**: `?admin=secrethub` (Strategic control center)

## 🏗️ Technical Architecture

- **Frontend**: Vite + React SPA (`src/App.jsx`)
- **Backend**: FastAPI (Python) hosted on Vercel (`api/index.py`)
- **AI Engine**: Google Gemini (Flash 1.5/2.0) with multi-model fallback.
- **Integrations**:
  - **Facebook Graph API**: For Messenger, Page Feed, and Post Publishing.
  - **Google Sheets**: For real-time Lead CRM logging via Google Apps Script.
  - **Vapi**: (Optional) For AI Voice Employee capabilities.

## 🌟 Core Features

- **Secret Hub (Marketing Portal)**:
  - **Draft Approval**: Omni generates post drafts with DALL-E prompts; admins review, edit, and publish directly to the FB Timeline.
  - **Unified Lead Tracker**: A merged view of Messenger threads and Facebook Feed commenters with one-click AI "Quick-Action" follow-up buttons.
  - **Live Engagement Monitor**: Real-time tracking of likes, comments, and reactions on Sethcon's Facebook page.
  - **Live CRM Database**: Embedded Google Sheet tracking HOT/WARM leads.

- **Omni-Hunter Protocol**:

  - Consultative "Hunter" logic across 5 pillars: Technology, Security, IT Solutions, Cablings, and HR.
  - Automated lead qualification and scoring (HOT/WARM/COLD).
  - **Auto-Reply**: Detects public comments on FB posts, replies publicly, and "slides into DMs" for conversion.

## 📅 Pending Tasks / Next Steps

1. **Lead Verification**: Ensure "Quick-Action" buttons correctly trigger and engage with leads from the Secret Hub.
2. **Engagement Post Automation**: Refine the logic for Omni to suggest posts based on trending topics or specific promotional seasons (e.g., 25k AI Promo).
3. **Client Dashboard Expansion**: Enhancing the "Mockup Factory" to allow direct editing of `clients.json` from the UI.
4. **CRM Integration**: Finalize the two-way sync between Google Sheets and the Lead Tracker.

## 🧠 Memory Log

- **2026-03-24**: Finalized Secret Hub implementation, including the visual post preview and Lead Inbox.
- **2026-03-25**: Documented Sethcon Omni AI project structure. Implemented **Unified Lead Tracker** to merge messenger and comment-based leads. Migrated hardcoded configs to `api/clients.json` for multi-tenant support. Added **Quick-Action Suggestion Buttons** (25k Promo, Security, etc.) to the Admin Hub for proactive marketing. **Updated**: Implemented `POST /api/admin/save_client` for persistent multi-tenant config updates. Added `setup_fb.py` for permanent Page Access Token generation. **Enhanced**: Refined `suggest_post` with custom promo context, added loading indicators to Lead Inbox, and integrated Builder with `save_client` for direct persistence. **New**: Implemented **Live Feed Persistence** by fetching recent comments directly from the Facebook Graph API. **Completed**: Implemented **Private Replies** (`/{comment_id}/private_replies`) for automated DM conversion of commenters. Integrated manual "📩 Private Reply" trigger in Lead Inbox. Resolved "Ready to use (0)" blocker via forced Graph Explorer activation. **Build V9 Upgrade**: Implemented **Daily Automated Post Suggestions** and the **Marketing Strategy Hub** (targeting all 5 SETHCON pillars). Build **V9** Live.
