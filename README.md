# 💊 MediTrack - Medicine Reminder & Adherence App

A comprehensive, mobile-first web application for medicine reminder and adherence tracking. Built with **Python (Flask)**, **Firebase**, and modern web technologies.

---

## ✨ Features

### Core Features
- 🔐 **User Authentication** — Sign up, Login, Forgot Password
- 📋 **Dashboard** — Today's medicines, adherence overview, health tips
- 💊 **Medicine Management** — Add, edit, delete medicines with dosage, type, frequency
- 🔔 **Reminder System** — Browser notifications, in-app alerts, snooze
- 📊 **Adherence Tracking** — Daily, weekly, monthly reports with Chart.js
- 📜 **History** — View taken/skipped medicines with date filters

### Extra Features
- 💧 **Water Intake Tracker** — Track daily water consumption
- 🆘 **Emergency Contacts** — Quick access to important contacts
- 💡 **Health Tips** — Daily rotating health advice
- 🔍 **Medicine Search** — Autocomplete suggestions for medicine names

### UI/UX
- 🎨 **Modern Healthcare Design** — Green & blue color palette
- 🌙 **Dark & Light Mode** — System preference aware
- 📱 **Mobile-First Responsive** — Works on all screen sizes
- ✨ **Glassmorphism & Animations** — Premium card-based layout
- 🔔 **Browser Push Notifications** — Never miss a dose

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.x, Flask |
| Database | Firebase Firestore |
| Auth | Firebase Authentication |
| Notifications | Browser Notification API |
| Frontend | HTML5, CSS3, JavaScript |
| Charts | Chart.js |
| PWA | Service Worker, Web Manifest |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### 1. Clone & Install

```bash
# Navigate to project directory
cd hackthon

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run in Demo Mode (No Firebase Required!)

The app runs in **Demo Mode** by default, using in-memory storage. No Firebase setup needed!

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

### 3. (Optional) Configure Firebase

To use Firebase for persistent data:

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Create a new project
3. Enable **Authentication** → Email/Password
4. Create a **Firestore Database**
5. Go to Project Settings → Service Accounts → Generate new private key
6. Save the JSON file as `serviceAccountKey.json` in the project root
7. Copy your web app config from Project Settings → General → Web Apps

Create a `.env` file:

```env
DEMO_MODE=False
SECRET_KEY=your-super-secret-key
FIREBASE_API_KEY=your-firebase-api-key
FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_STORAGE_BUCKET=your-project.appspot.com
FIREBASE_MESSAGING_SENDER_ID=000000000000
FIREBASE_APP_ID=1:000000000000:web:0000000000000
```

---

## 📁 Project Structure

```
hackthon/
├── app.py                      # Flask application entry point
├── config.py                   # App configuration
├── firebase_config.py          # Firebase initialization
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (create this)
├── serviceAccountKey.json      # Firebase credentials (add this)
│
├── routes/                     # Flask route blueprints
│   ├── auth_routes.py          # Authentication endpoints
│   ├── medicine_routes.py      # Medicine CRUD endpoints
│   ├── reminder_routes.py      # Reminder actions
│   ├── history_routes.py       # History & adherence data
│   └── extras_routes.py        # Water, contacts, tips
│
├── services/                   # Business logic layer
│   ├── auth_service.py         # Auth operations
│   ├── medicine_service.py     # Medicine operations
│   ├── reminder_service.py     # Reminder operations
│   └── adherence_service.py    # Adherence calculations
│
├── templates/                  # Jinja2 HTML templates
│   ├── base.html               # Base layout
│   ├── index.html              # Login page
│   ├── signup.html             # Registration
│   ├── forgot_password.html    # Password reset
│   ├── dashboard.html          # Main dashboard
│   ├── medicines.html          # Medicine list
│   ├── add_medicine.html       # Add/edit form
│   ├── history.html            # History page
│   ├── profile.html            # User profile
│   ├── adherence.html          # Charts & reports
│   └── extras.html             # Water, contacts, tips
│
└── static/                     # Static assets
    ├── css/
    │   ├── style.css           # Design system
    │   ├── components.css      # UI components
    │   ├── dashboard.css       # Dashboard styles
    │   ├── auth.css            # Auth page styles
    │   └── responsive.css      # Media queries
    ├── js/
    │   ├── app.js              # Core app logic
    │   ├── auth.js             # Auth handlers
    │   ├── dashboard.js        # Dashboard module
    │   ├── medicines.js        # Medicine CRUD
    │   ├── reminders.js        # Notification system
    │   ├── history.js          # History module
    │   ├── charts.js           # Chart.js integration
    │   ├── extras.js           # Extras module
    │   └── theme.js            # Dark/light mode
    ├── sw.js                   # Service worker
    └── manifest.json           # PWA manifest
```

---

## 🗄️ Database Schema

### Firestore Collections

**users/{uid}**
| Field | Type | Description |
|-------|------|-------------|
| uid | string | Unique user ID |
| name | string | Display name |
| email | string | Email address |
| createdAt | string | ISO timestamp |
| emergencyContacts | array | Emergency contact objects |
| preferences | object | {theme: 'light'/'dark'} |

**medicines/{medicineId}**
| Field | Type | Description |
|-------|------|-------------|
| medicineId | string | Unique medicine ID |
| userId | string | Owner user ID |
| medicineName | string | Medicine name |
| dosage | string | Dosage (e.g., "500mg") |
| type | string | tablet/capsule/syrup/injection |
| frequency | string | once/twice/thrice/custom |
| reminderTimes | array | ["08:00", "14:00"] |
| startDate | string | YYYY-MM-DD |
| endDate | string | YYYY-MM-DD (optional) |
| status | string | active/completed/paused |

**history/{historyId}**
| Field | Type | Description |
|-------|------|-------------|
| userId | string | User ID |
| medicineId | string | Medicine ID |
| medicineName | string | Medicine name |
| scheduledTime | string | HH:MM |
| actionTime | string | ISO timestamp |
| action | string | taken/skipped |
| date | string | YYYY-MM-DD |

---

## 🚢 Deployment

### Deploy to Render

1. Push code to GitHub
2. Go to [render.com](https://render.com)
3. New → Web Service → Connect repository
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `gunicorn app:app`
6. Add environment variables from `.env`

### Deploy to Railway

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login & deploy
railway login
railway init
railway up
```

---

## 📄 License

MIT License - Feel free to use for your projects!

---

Made with ❤️ by MediTrack Team
