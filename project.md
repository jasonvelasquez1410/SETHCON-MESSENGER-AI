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
- **2026-03-25**: Finalized Build V9.3 with Persistent Image Seeding. **Build V10-V12**: Manual Media and Visual Locking. **Build V13**: Full Page Connection verified with permanent Page Access Token. **Build V14**: Added Server Diagnostics for live troubleshooting. **Build V15**: Fixed visual rotation via Deterministic Hashing.
- **2026-03-26**:
  - **Build V16**: Successfully implemented **Async Background Tasks** to avoid Vercel 10s timeouts for AI suggestions.
  - **Build V17**: Overhauled UI to a **"Text-First" Flow**—Omni writes the copy immediately, and the user chooses whether to add AI visuals or manual uploads.
  - **Build V18**: Enabled **Public Comment Replies** in the Hub. Manual replies now trigger both a visible public response on Facebook and a private DM, maximizing marketing reach. Omni is now fully operational across both private and public channels.
  - **Build V19**:
    - **Client Manager**: Added a dropdown to instantly switch and edit different client configurations from `clients.json`.
    - **Dynamic Marketing**: Added a "Custom Context" field for Omni to generate more specific, tailored promotional posts.
    - **Two-Way CRM Sync**: Implemented a "Sync Sheets" feature to pull leads directly from the Google Sheet back into the Hub.
