<div align="center">

# MediTrack

### Medicine Reminder & Adherence Tracking App

---

**Team:** MediTrack Team  
**Track:** Healthcare  
**Built with:** Python (Flask) · Firebase · Chart.js · PWA  
**Date:** June 2026  

</div>

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [What We Built](#what-we-built)
3. [Features](#features)
4. [How It Works (Architecture)](#how-it-works)
5. [Tech Stack](#tech-stack)
6. [Database Schema](#database-schema)
7. [API Reference](#api-reference)
8. [User Flow](#user-flow)
9. [Design & UI Choices](#design--ui-choices)
10. [PWA Support](#pwa-support)
11. [Security](#security)
12. [How to Run](#how-to-run)
13. [Stats](#stats)
14. [What's Next](#whats-next)
15. [Challenges We Faced](#challenges-we-faced)
16. [Final Thoughts](#final-thoughts)

---

## Problem Statement

This project started with a simple observation — a lot of people around us, especially older family members, struggle to keep up with their medicines. They forget doses, mix up timings, or just stop taking them when they feel better.

Turns out, this isn't just a "our family" thing. According to the WHO, about **50% of patients** with chronic diseases don't take their medicines properly. In the US alone, that leads to roughly 125,000 preventable deaths every year and costs the healthcare system around $300 billion annually.

We dug into *why* people skip their meds and found a few recurring themes:

- **They simply forget.** Life gets busy, and pills aren't top of mind.
- **The schedule is confusing.** When you're taking 3-4 different medicines at different times, it's easy to lose track.
- **There's no way to see progress.** Unlike fitness apps where you see your steps going up, there's nothing telling you "hey, you've been consistent this week."
- **Regular alarms don't cut it.** A phone alarm goes off, you hit dismiss, and that's it. No follow-up, no tracking.
- **No motivation to keep going.** Without any feedback loop, sticking to a schedule feels pointless.

We wanted to fix all of this in one place.

---

## What We Built

MediTrack is a web app (works on phones too — it's a PWA) that helps people manage their medicines properly. You add your medicines, set reminder times, and the app handles the rest — notifications, tracking, reports, everything.

Here's the quick pitch of how it's different from a basic reminder:

| Regular Reminder Apps | MediTrack |
|---|---|
| Just rings an alarm | Sends a notification with Take / Snooze / Skip buttons |
| No history or tracking | Tracks every dose — taken or missed — with timestamps |
| Works only on desktop | Mobile-first design, installable as a PWA |
| That's about it | Water tracker, emergency contacts, health tips, dark mode |
| Needs internet | Has offline support via Service Worker |

The big idea is: don't just remind — actually help people build a habit and *see* their progress.

---

## Features

### Authentication
We built a full auth system — signup, login, password reset. It works with Firebase Auth in production, but for the hackathon demo we have an in-memory mode so judges can try it instantly without setting up any Firebase project. Just create an account and you're in.

### Dashboard
This is the main screen after login. It shows:
- A greeting based on the time of day (small touch, but feels nice)
- Today's medicine schedule with current status for each dose
- Quick stats — total medicines, how many taken today, how many still pending
- A weekly adherence ring so you can see your consistency at a glance
- Some smart insights generated from your data (like "You tend to miss evening doses")
- A streak counter to keep you motivated

### Medicine Management
Full CRUD — add, edit, delete medicines. Each medicine has:
- Name (with autocomplete from a list of 40+ common medicines)
- Dosage and type (tablet, capsule, syrup, injection)
- Frequency (once/twice/thrice daily or custom)
- Reminder times — you can set multiple per medicine
- Start and end dates
- Status (active, paused, completed)
- Optional notes for doctor's instructions

### Reminder System
This is the core of the app. When it's time to take a medicine:
- A browser push notification pops up (via Service Worker)
- The notification has three buttons: Take, Snooze, Skip
- If you snooze, it reminds you again after 10 minutes
- Everything gets logged — what you took, what you skipped, when you did it
- There's also an in-app modal if you have the app open

### Adherence Reports
We used Chart.js to build visual reports:
- **Weekly view** — bar chart showing taken vs skipped per day
- **Monthly view** — 30-day trend line
- Breakdown of which medicines you miss the most
- Day-of-week analysis (we noticed some people consistently miss weekend doses)
- Overall adherence percentage

### History
A full log of all your medicine actions. You can filter by date range and by action type (taken/skipped/all). Every entry has a timestamp, so there's a proper audit trail.

### Extra Features
- **Water tracker** — simple glass counter with a daily goal of 8 glasses
- **Emergency contacts** — store important phone numbers, one-tap to call
- **Health tips** — we wrote 30 tips that rotate daily (3 per day)
- **Dark mode** — toggleable from any page, remembers your preference

---

## How It Works

We kept the architecture fairly standard — nothing fancy, just clean separation so that the code doesn't become a mess.

```
┌───────────────────────────────────────────────┐
│           FRONTEND (Browser / PWA)            │
│  11 HTML templates + 5 CSS files + 9 JS files │
├───────────────────────────────────────────────┤
│           ROUTES (Flask Blueprints)           │
│  5 blueprints: auth, medicine, reminder,      │
│                history, extras                │
├───────────────────────────────────────────────┤
│           SERVICES (Business Logic)           │
│  4 services: auth, medicine, reminder,        │
│              adherence                        │
├───────────────────────────────────────────────┤
│           DATABASE                            │
│  Firebase Firestore (prod) or In-Memory (demo)│
└───────────────────────────────────────────────┘
```

The important design decision here was the **dual-mode data layer**. Every service function checks a `DEMO_MODE` flag — if it's `True`, data goes into Python dictionaries in memory. If it's `False`, it talks to Firebase Firestore. This means you can demo the entire app without configuring anything, and when you're ready to go live, just flip one config variable.

The frontend is plain HTML/CSS/JS with Jinja2 templating. No React, no Vue — we didn't need a frontend framework for this. The JS is split into modules (app.js, auth.js, dashboard.js, etc.) so each page loads only what it needs.

---

## Tech Stack

### Backend

| What | Version | Why we used it |
|------|---------|----------------|
| Python | 3.8+ | Everyone on the team knows it well |
| Flask | 3.1.1 | Simple, gets out of your way, perfect for this scale |
| Firebase Admin SDK | 6.6.0 | Handles all the Firestore and Auth stuff server-side |
| python-dotenv | 1.1.0 | Keeps API keys out of the code |
| Requests | 2.32.3 | For hitting Firebase's REST auth endpoints |
| Gunicorn | 23.0.0 | Production server (for deployment) |

### Frontend

| What | Why |
|------|-----|
| HTML5 + Jinja2 | Server-rendered templates — fast initial load, good for SEO |
| CSS3 (vanilla) | Custom design system with CSS variables for theming |
| Vanilla JS | No build step needed, keeps things simple |
| Chart.js 4 | Makes great-looking charts without much code |
| Lucide Icons | Clean, consistent icons throughout the app |

### Why not React/Next.js?

Honestly, we considered it. But for a hackathon project, we didn't want to spend time fighting with build tools, webpack configs, and state management. Vanilla JS with modular files was fast to develop and the app doesn't need client-side routing or complex state. We got 9 JS modules working smoothly without any framework overhead.

### Why Firebase over a regular SQL database?

A few reasons: no need to set up a server, built-in authentication, and real-time capabilities if we need them later. Plus, the free tier is generous enough for a hackathon and early users.

---

## Database Schema

We're using Firestore (NoSQL), so the data is stored in collections. Here's the structure:

### users/{uid}
| Field | Type | What it stores |
|-------|------|----------------|
| uid | string | User's unique ID |
| name | string | Display name |
| email | string | Email address |
| createdAt | string | When they signed up (ISO format) |
| emergencyContacts | array | List of emergency contact objects |
| preferences | object | Settings like {theme: 'light'} |

### medicines/{medicineId}
| Field | Type | What it stores |
|-------|------|----------------|
| medicineId | string | Auto-generated unique ID |
| userId | string | Which user owns this medicine |
| medicineName | string | Name of the medicine |
| dosage | string | Like "500mg" or "2 tablets" |
| type | string | tablet / capsule / syrup / injection |
| frequency | string | once / twice / thrice / custom |
| reminderTimes | array | e.g. ["08:00", "14:00", "20:00"] |
| startDate | string | When to start (YYYY-MM-DD) |
| endDate | string | When to stop (optional) |
| status | string | active / paused / completed |

### history/{historyId}
| Field | Type | What it stores |
|-------|------|----------------|
| historyId | string | Unique record ID |
| userId | string | User reference |
| medicineId | string | Medicine reference |
| medicineName | string | Denormalized for quick display |
| scheduledTime | string | When it was supposed to be taken |
| actionTime | string | When the user actually responded |
| action | string | "taken" or "skipped" |
| date | string | YYYY-MM-DD |
| timestamp | float | Unix timestamp (for sorting) |

### Relationships
- One user → many medicines
- One user → many history records
- One medicine → many history records
- One medicine → many snooze records

---

## API Reference

We've got about 20+ endpoints. Here are the main ones:

### Auth
| Method | Endpoint | What it does |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Creates a new account |
| POST | `/api/auth/login` | Logs in, starts a session |
| POST | `/api/auth/forgot-password` | Sends reset email |
| GET | `/api/auth/profile` | Returns user data |
| PUT | `/api/auth/profile` | Updates name, contacts, etc. |
| GET | `/logout` | Clears session, redirects to login |

### Medicines
| Method | Endpoint | What it does |
|--------|----------|-------------|
| GET | `/api/medicines` | All medicines for logged-in user |
| POST | `/api/medicines` | Adds a new medicine |
| GET | `/api/medicines/<id>` | Single medicine details |
| PUT | `/api/medicines/<id>` | Edit a medicine |
| DELETE | `/api/medicines/<id>` | Remove a medicine |
| GET | `/api/medicines/today` | Only today's active ones |
| GET | `/api/medicines/search?q=para` | Autocomplete suggestions |

### Reminders
| Method | Endpoint | What it does |
|--------|----------|-------------|
| POST | `/api/reminders/take` | Marks a dose as taken |
| POST | `/api/reminders/skip` | Marks a dose as skipped |
| POST | `/api/reminders/snooze` | Delays reminder by 10 min |
| GET | `/api/reminders/status` | Today's status map |

### Reports & History
| Method | Endpoint | What it does |
|--------|----------|-------------|
| GET | `/api/history` | Filtered history records |
| GET | `/api/adherence/weekly` | Last 7 days, chart-ready data |
| GET | `/api/adherence/monthly` | Last 30 days with weekly breakdown |
| GET | `/api/adherence/missed` | Most-skipped medicines |

### Extras
| Method | Endpoint | What it does |
|--------|----------|-------------|
| GET/POST | `/api/water` | Water intake for today |
| GET/POST | `/api/emergency-contacts` | Manage contacts |
| GET | `/api/health-tips` | 3 random tips for today |

All protected endpoints check for an active session before doing anything. If you're not logged in, you get a 401.

---

## User Flow

The typical flow looks like this:

1. **Sign up / Log in** → land on the dashboard
2. **Add your medicines** → set dosage, times, frequency
3. **Go about your day** → the app checks reminder times in the background
4. **Get a notification** when it's time → tap Take, Snooze, or Skip
5. **Check your progress** on the adherence page → see charts and stats
6. Over time, you build a streak and your adherence percentage goes up

If a user snoozes, the app waits 10 minutes and notifies again. Everything — every take, every skip, every snooze — gets recorded with a timestamp.

---

## Design & UI Choices

We went with a healthcare-friendly color palette — teals and greens mostly, because they feel calming and medical without being boring. The accent color is amber for things that need attention (pending reminders, warnings).

Some specific decisions:
- **Mobile-first layout**: We designed for phones first, then scaled up. On mobile, there's a bottom navigation bar (5 tabs). On desktop, it switches to a fixed sidebar.
- **Glassmorphism cards**: The medicine cards and stat boxes use a frosted-glass effect. It looks modern and makes the UI feel more layered.
- **Dark mode**: Built using CSS variables. When you toggle the theme, every color in the app changes through the variables — no hardcoded colors anywhere. Your preference saves to localStorage.
- **Skeleton loaders**: Instead of showing a blank page while data loads, we show animated placeholder shapes. Small detail, but it makes the app feel faster.
- **Floating Action Button**: On desktop, there's a round "+" button in the bottom-right corner to quickly add a new medicine.

### Breakpoints
- Under 640px → phone layout (bottom nav, single column)
- 640px to 1024px → tablet layout (2 columns, collapsible sidebar)
- Over 1024px → desktop layout (fixed sidebar, 3-column grid)

---

## PWA Support

MediTrack works as a Progressive Web App. That means:
- You can "install" it on your home screen from the browser
- It has a Service Worker that caches static assets for offline use
- Push notifications work even when the tab isn't active
- It opens in standalone mode (no browser URL bar) so it feels like a native app

The caching strategy is simple:
- **Page requests**: Try network first, fall back to cache if offline
- **Static files** (CSS, JS): Cache them, update in background
- **API calls**: Always go to network, never cache (we want fresh data)

---

## Security

A few things we've done on the security front:

- Passwords are hashed (SHA-256 in demo mode, Firebase Auth handles it in production)
- All API endpoints check for a valid session before responding
- Users can only access their own data — every query filters by userId
- API keys and secrets live in `.env` files, never committed to git
- Server-side validation on all inputs (medicine type must be from a fixed list, email format check, password length check, etc.)
- Ownership verification on edit/delete — you can't modify someone else's medicine even if you guess the ID

---

## How to Run

### The quick way (no Firebase setup needed)

```bash
cd hackthon

# Set up virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

# Install packages
pip install -r requirements.txt

# Start the app
python app.py
```

Open `http://localhost:5000` in your browser. Create any account — it's demo mode, so data is stored in memory. Play around, add medicines, check the dashboard.

### For production (with Firebase)

1. Create a Firebase project, enable Auth (email/password) and Firestore
2. Download the service account key JSON, put it in the project root as `serviceAccountKey.json`
3. Copy `.env.example` to `.env`, fill in your Firebase config values
4. Set `DEMO_MODE=False`
5. Run with `python app.py` or `gunicorn app:app` for production

---

## Stats

Some numbers from the codebase:

| | Count |
|---|---|
| Total lines of code | ~8,300 |
| Python (backend) | ~2,450 lines |
| JavaScript (frontend) | ~2,250 lines |
| CSS (styling) | ~2,125 lines |
| HTML (templates) | ~970 lines |
| Total files | 42 |
| API endpoints | 20+ |
| Pages | 11 |
| JS modules | 9 |
| CSS files | 5 |
| Flask blueprints | 5 |
| Service classes | 4 |
| Common medicines in autocomplete | 40+ |
| Health tips in the library | 30 |

---

## What's Next

If we continue working on this after the hackathon, here's what we'd add:

**Short-term (next few weeks):**
- WhatsApp or SMS notifications (browser notifications are great, but not everyone keeps their browser open)
- A basic drug interaction checker using a public API
- Export adherence reports as PDF (useful for showing your doctor)

**Medium-term (1-2 months):**
- A prescription scanner using OCR — take a photo of your prescription and the app auto-fills the medicine details
- Family mode — manage medicines for parents or kids from one account
- A doctor-facing dashboard where healthcare providers can see their patients' adherence data

**Long-term (if this becomes a real product):**
- Wearable integration (smartwatch notifications)
- Multi-language support (Hindi, regional languages)
- Integration with pharmacy systems for refill reminders
- Hospital partnerships for post-discharge care management

---

## Challenges We Faced

**Getting notifications to work reliably** was probably the hardest part. Service Workers have a lot of quirks — they run in a separate thread, they have their own lifecycle, and testing them locally is annoying because you need HTTPS (or localhost). We spent a good amount of time just getting the notification → action → API call flow to work smoothly.

**The dual database approach** (Firebase vs in-memory) seemed like a nice idea, but it meant writing every data access function twice, essentially. We solved this by putting the `if DEMO_MODE` check inside each service function rather than creating separate classes. It's not the most elegant solution, but it works and keeps things readable.

**Making Chart.js responsive on mobile** was trickier than expected. The default charts looked fine on desktop but were cramped on phones. We had to play with aspect ratios, font sizes, and legend positioning quite a bit.

**Dark mode across 5 CSS files** required us to use CSS variables everywhere from the start. If we'd hardcoded even a few colors, switching themes would've been a nightmare. Lesson learned: set up your design tokens early.

**Mobile navigation** was a design challenge. We ended up with two completely separate nav systems — a sidebar for desktop and a bottom bar for mobile. They share the same links but look completely different. Getting the active states and transitions right took some back-and-forth.

### What we learned

- Starting with a clear folder structure (routes, services, templates) saved us a lot of headaches later
- Demo mode is worth the extra effort — being able to show a working app without any setup is a huge advantage at hackathons
- PWAs are seriously underrated — with a Service Worker and a manifest file, you get installability and offline support almost for free
- Charts and streaks make boring things fun. Seeing your adherence go from 60% to 85% is genuinely motivating
- Mobile-first isn't just a buzzword — when you design for the smallest screen first, the desktop version almost designs itself

---

## Final Thoughts

MediTrack started as a hackathon project, but we genuinely think it solves a real problem. Half the world's patients don't take their meds properly — not because they don't care, but because they don't have the right tools. A simple, good-looking app that reminds you, tracks you, and shows you your progress can actually make a difference.

We're not claiming this will solve medication non-adherence overnight. But if it helps even a few people stay consistent with their medicines, that's a win in our books.

The app is fully functional right now — you can run it, create an account, add medicines, get reminders, and see your adherence charts. No placeholder screens, no "coming soon" sections. Everything works.

---

<div align="center">

**Built by MediTrack Team — Hackathon 2026**

</div>
