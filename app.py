"""
MediTrack - Medicine Reminder & Adherence App
Complete Single-File Flask Application

All configuration, services, routes, and app logic in one file.
Run with: python app.py

Author: MediTrack Team
Version: 1.0.0
"""

import os
import sys
import uuid
import hashlib
import random
import requests as http_requests
from datetime import datetime, date, timedelta
from collections import defaultdict
from functools import wraps

from flask import (
    Flask, Blueprint, request, jsonify, render_template,
    session, redirect, url_for
)

# Fix Windows console encoding for emoji/unicode
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


# ╔══════════════════════════════════════════════════════════════════╗
# ║                     CONFIGURATION                               ║
# ╚══════════════════════════════════════════════════════════════════╝

class Config:
    """Application configuration settings."""

    SECRET_KEY = os.getenv('SECRET_KEY', 'meditrack-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

    # Firebase Settings
    FIREBASE_CREDENTIALS_PATH = os.getenv('FIREBASE_CREDENTIALS_PATH', 'serviceAccountKey.json')
    FIREBASE_API_KEY = os.getenv('FIREBASE_API_KEY', 'YOUR_FIREBASE_API_KEY')

    FIREBASE_CONFIG = {
        'apiKey': os.getenv('FIREBASE_API_KEY', 'YOUR_FIREBASE_API_KEY'),
        'authDomain': os.getenv('FIREBASE_AUTH_DOMAIN', 'your-project.firebaseapp.com'),
        'projectId': os.getenv('FIREBASE_PROJECT_ID', 'your-project-id'),
        'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET', 'your-project.appspot.com'),
        'messagingSenderId': os.getenv('FIREBASE_MESSAGING_SENDER_ID', '000000000000'),
        'appId': os.getenv('FIREBASE_APP_ID', '1:000000000000:web:0000000000000000'),
        'vapidKey': os.getenv('FIREBASE_VAPID_KEY', 'YOUR_VAPID_KEY')
    }

    # Demo mode: uses in-memory storage instead of Firebase
    DEMO_MODE = os.getenv('DEMO_MODE', 'True').lower() == 'true'

    APP_NAME = 'MediTrack'
    APP_VERSION = '1.0.0'

    # Health Tips Collection
    HEALTH_TIPS = [
        "Drink at least 8 glasses of water daily to stay hydrated.",
        "Regular exercise for 30 minutes can improve your heart health.",
        "Aim for 7-9 hours of quality sleep every night.",
        "Include more fruits and vegetables in your daily diet.",
        "Always take medicines at the same time for better effectiveness.",
        "Practice deep breathing for 5 minutes to reduce stress.",
        "Take a short walk after meals to aid digestion.",
        "An apple a day keeps the doctor away - eat seasonal fruits!",
        "Get 15 minutes of sunlight daily for Vitamin D.",
        "Monitor your blood pressure regularly if you're on medication.",
        "Brush twice daily and floss for better oral health.",
        "Follow the 20-20-20 rule to reduce eye strain from screens.",
        "Keep your brain active with puzzles and reading.",
        "Avoid smoking and exposure to secondhand smoke.",
        "Wash your hands frequently to prevent infections.",
        "Keep a health journal to track your symptoms and progress.",
        "Include calcium-rich foods for stronger bones.",
        "Avoid screens 30 minutes before bedtime for better sleep.",
        "Schedule regular health checkups every 6 months.",
        "Herbal teas like chamomile can help with relaxation.",
        "Eating bananas can help maintain healthy blood pressure.",
        "Reduce salt intake to less than 5 grams per day.",
        "A handful of nuts daily provides essential healthy fats.",
        "Set water reminders just like medicine reminders!",
        "Laughter is the best medicine - stay happy and positive!",
        "Broccoli is a superfood packed with vitamins and minerals.",
        "Set realistic health goals and track your progress.",
        "Stay socially connected for better mental health.",
        "Use health apps to stay on track with your wellness goals.",
        "A consistent bedtime routine improves sleep quality."
    ]


# ╔══════════════════════════════════════════════════════════════════╗
# ║                  FIREBASE INITIALIZATION                        ║
# ╚══════════════════════════════════════════════════════════════════╝

# Try importing firebase_admin (optional for demo mode)
try:
    import firebase_admin
    from firebase_admin import credentials, firestore, auth as firebase_auth_module
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    firebase_admin = None
    firebase_auth_module = None


def initialize_firebase():
    """Initialize Firebase Admin SDK. Returns Firestore client or None."""
    if Config.DEMO_MODE:
        print("[INFO] MediTrack running in DEMO MODE (no Firebase connection)")
        print("       Set DEMO_MODE=False in .env after configuring Firebase")
        return None

    if not FIREBASE_AVAILABLE:
        print("[WARN] firebase-admin package not installed")
        print("       Install with: pip install firebase-admin")
        print("       Falling back to DEMO MODE...")
        return None

    try:
        if not firebase_admin._apps:
            cred_path = Config.FIREBASE_CREDENTIALS_PATH
            if not os.path.exists(cred_path):
                print(f"[WARN] Firebase credentials not found: {cred_path}")
                print("       Falling back to DEMO MODE...")
                return None

            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            print("[OK] Firebase Admin SDK initialized successfully")

        return firestore.client()

    except Exception as e:
        print(f"[ERROR] Firebase initialization error: {e}")
        print("        Falling back to DEMO MODE...")
        return None


# Initialize Firebase
db = initialize_firebase()


def get_db():
    """Get Firestore database client."""
    return db


def get_auth():
    """Get Firebase Auth module."""
    if Config.DEMO_MODE or db is None:
        return None
    return firebase_auth_module


# ╔══════════════════════════════════════════════════════════════════╗
# ║               IN-MEMORY DEMO STORAGE                            ║
# ╚══════════════════════════════════════════════════════════════════╝

demo_users = {}
demo_medicines = {}
demo_history = {}
demo_snoozes = {}
demo_water = {}

# Common Medicine Names for Search Suggestions
COMMON_MEDICINES = [
    "Paracetamol", "Ibuprofen", "Amoxicillin", "Azithromycin",
    "Metformin", "Amlodipine", "Atorvastatin", "Omeprazole",
    "Losartan", "Cetirizine", "Pantoprazole", "Montelukast",
    "Dolo 650", "Crocin", "Combiflam", "Allegra",
    "Aspirin", "Ciprofloxacin", "Doxycycline", "Metoprolol",
    "Diclofenac", "Ranitidine", "Levothyroxine", "Lisinopril",
    "Gabapentin", "Prednisone", "Insulin", "Salbutamol",
    "Vitamin D3", "Vitamin B12", "Vitamin C", "Iron Supplement",
    "Calcium Supplement", "Multivitamin", "Omega-3", "Folic Acid",
    "Cough Syrup", "ORS Powder", "Antacid Gel", "Eye Drops"
]

VALID_TYPES = ['tablet', 'capsule', 'syrup', 'injection']
VALID_FREQUENCIES = ['once', 'twice', 'thrice', 'custom']


# ╔══════════════════════════════════════════════════════════════════╗
# ║                  AUTH SERVICE                                    ║
# ╚══════════════════════════════════════════════════════════════════╝

def _hash_password(password):
    """Simple password hashing for demo mode."""
    return hashlib.sha256(password.encode()).hexdigest()


def create_user(email, password, name):
    """Create a new user account."""
    if not email or not password or not name:
        return {'success': False, 'error': 'All fields are required'}
    if len(password) < 6:
        return {'success': False, 'error': 'Password must be at least 6 characters'}
    if '@' not in email or '.' not in email:
        return {'success': False, 'error': 'Please enter a valid email address'}

    if Config.DEMO_MODE:
        # Check if email already exists
        for user in demo_users.values():
            if user['email'] == email:
                return {'success': False, 'error': 'Email already registered'}

        uid = str(uuid.uuid4())[:8]
        demo_users[uid] = {
            'uid': uid, 'name': name, 'email': email,
            'password': _hash_password(password),
            'createdAt': datetime.now().isoformat(),
            'emergencyContacts': [],
            'preferences': {'theme': 'light'}
        }
        return {
            'success': True, 'uid': uid,
            'token': f'demo-token-{uid}',
            'user': {'uid': uid, 'name': name, 'email': email}
        }
    else:
        try:
            auth = get_auth()
            db_client = get_db()
            user_record = auth.create_user(email=email, password=password, display_name=name)
            user_data = {
                'uid': user_record.uid, 'name': name, 'email': email,
                'createdAt': datetime.now().isoformat(),
                'emergencyContacts': [], 'preferences': {'theme': 'light'}
            }
            db_client.collection('users').document(user_record.uid).set(user_data)

            sign_in = _sign_in_with_email(email, password)
            token = sign_in.get('token', '') if sign_in.get('success') else ''
            return {
                'success': True, 'uid': user_record.uid,
                'token': token, 'user': user_data
            }
        except Exception as e:
            error_msg = str(e)
            if 'EMAIL_EXISTS' in error_msg:
                return {'success': False, 'error': 'Email already registered'}
            return {'success': False, 'error': f'Registration failed: {error_msg}'}


def login_user(email, password):
    """Authenticate user with email and password."""
    if not email or not password:
        return {'success': False, 'error': 'Email and password are required'}

    if Config.DEMO_MODE:
        hashed = _hash_password(password)
        for uid, user in demo_users.items():
            if user['email'] == email and user['password'] == hashed:
                return {
                    'success': True, 'uid': uid,
                    'token': f'demo-token-{uid}',
                    'user': {'uid': uid, 'name': user['name'], 'email': user['email']}
                }
        return {'success': False, 'error': 'Invalid email or password'}
    else:
        return _sign_in_with_email(email, password)


def _sign_in_with_email(email, password):
    """Sign in using Firebase Auth REST API."""
    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={Config.FIREBASE_API_KEY}"
        payload = {'email': email, 'password': password, 'returnSecureToken': True}
        response = http_requests.post(url, json=payload, timeout=10)
        data = response.json()

        if response.status_code == 200:
            return {
                'success': True, 'uid': data['localId'],
                'token': data['idToken'],
                'user': {'uid': data['localId'], 'email': data['email'], 'name': data.get('displayName', '')}
            }
        else:
            msg = data.get('error', {}).get('message', 'Login failed')
            if 'INVALID_PASSWORD' in msg or 'EMAIL_NOT_FOUND' in msg:
                return {'success': False, 'error': 'Invalid email or password'}
            return {'success': False, 'error': msg}
    except http_requests.exceptions.Timeout:
        return {'success': False, 'error': 'Connection timeout. Please try again.'}
    except Exception as e:
        return {'success': False, 'error': f'Login failed: {str(e)}'}


def send_password_reset(email):
    """Send password reset email."""
    if not email:
        return {'success': False, 'error': 'Email is required'}

    if Config.DEMO_MODE:
        for user in demo_users.values():
            if user['email'] == email:
                return {'success': True, 'message': 'Password reset link sent (demo mode)'}
        return {'success': False, 'error': 'Email not found'}

    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={Config.FIREBASE_API_KEY}"
        payload = {'requestType': 'PASSWORD_RESET', 'email': email}
        response = http_requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            return {'success': True, 'message': 'Password reset email sent successfully'}
        return {'success': False, 'error': 'Failed to send reset email.'}
    except Exception as e:
        return {'success': False, 'error': f'Error: {str(e)}'}


def get_user_profile(uid):
    """Get user profile data."""
    if Config.DEMO_MODE:
        user = demo_users.get(uid)
        if user:
            return {k: v for k, v in user.items() if k != 'password'}
        return None

    try:
        doc = get_db().collection('users').document(uid).get()
        return doc.to_dict() if doc.exists else None
    except Exception:
        return None


def update_user_profile(uid, data):
    """Update user profile fields."""
    allowed = {'name', 'emergencyContacts', 'preferences'}
    filtered = {k: v for k, v in data.items() if k in allowed}
    if not filtered:
        return {'success': False, 'error': 'No valid fields to update'}

    if Config.DEMO_MODE:
        if uid in demo_users:
            demo_users[uid].update(filtered)
            return {'success': True}
        return {'success': False, 'error': 'User not found'}

    try:
        get_db().collection('users').document(uid).update(filtered)
        return {'success': True}
    except Exception as e:
        return {'success': False, 'error': f'Update failed: {str(e)}'}


# ╔══════════════════════════════════════════════════════════════════╗
# ║                  MEDICINE SERVICE                                ║
# ╚══════════════════════════════════════════════════════════════════╝

def validate_medicine_data(data):
    """Validate medicine input data. Returns (is_valid, error)."""
    for field in ['medicineName', 'dosage', 'type', 'frequency', 'startDate']:
        if not data.get(field):
            return False, f'{field} is required'
    if data['type'].lower() not in VALID_TYPES:
        return False, f'Invalid medicine type'
    if data['frequency'].lower() not in VALID_FREQUENCIES:
        return False, f'Invalid frequency'
    if not data.get('reminderTimes'):
        return False, 'At least one reminder time is required'
    return True, None


def add_medicine(user_id, data):
    """Add a new medicine for a user."""
    is_valid, error = validate_medicine_data(data)
    if not is_valid:
        return {'success': False, 'error': error}

    medicine_id = str(uuid.uuid4())[:12]
    medicine = {
        'medicineId': medicine_id, 'userId': user_id,
        'medicineName': data['medicineName'].strip(),
        'dosage': data['dosage'].strip(),
        'type': data['type'].lower(),
        'frequency': data['frequency'].lower(),
        'reminderTimes': data.get('reminderTimes', ['08:00']),
        'startDate': data['startDate'],
        'endDate': data.get('endDate', ''),
        'status': 'active',
        'notes': data.get('notes', ''),
        'createdAt': datetime.now().isoformat()
    }

    if Config.DEMO_MODE:
        demo_medicines[medicine_id] = medicine
        return {'success': True, 'medicineId': medicine_id, 'medicine': medicine}

    try:
        get_db().collection('medicines').document(medicine_id).set(medicine)
        return {'success': True, 'medicineId': medicine_id, 'medicine': medicine}
    except Exception as e:
        return {'success': False, 'error': f'Failed to add medicine: {str(e)}'}


def get_all_medicines(user_id):
    """Get all medicines for a user."""
    if Config.DEMO_MODE:
        return [m for m in demo_medicines.values() if m['userId'] == user_id]
    try:
        docs = get_db().collection('medicines').where('userId', '==', user_id).stream()
        return [doc.to_dict() for doc in docs]
    except Exception:
        return []


def get_medicine_by_id(medicine_id, user_id):
    """Get a single medicine by ID with ownership check."""
    if Config.DEMO_MODE:
        med = demo_medicines.get(medicine_id)
        return med if med and med['userId'] == user_id else None
    try:
        doc = get_db().collection('medicines').document(medicine_id).get()
        if doc.exists:
            data = doc.to_dict()
            return data if data['userId'] == user_id else None
        return None
    except Exception:
        return None


def get_todays_medicines(user_id):
    """Get medicines active and scheduled for today."""
    today = date.today().isoformat()
    all_meds = get_all_medicines(user_id)
    result = []
    for med in all_meds:
        if med['status'] != 'active':
            continue
        start = med.get('startDate', '')
        end = med.get('endDate', '')
        if start and today < start:
            continue
        if end and today > end:
            continue
        result.append(med)
    return result


def update_medicine(medicine_id, user_id, data):
    """Update an existing medicine."""
    existing = get_medicine_by_id(medicine_id, user_id)
    if not existing:
        return {'success': False, 'error': 'Medicine not found'}

    allowed = {'medicineName', 'dosage', 'type', 'frequency', 'reminderTimes',
               'startDate', 'endDate', 'status', 'notes'}
    filtered = {k: v for k, v in data.items() if k in allowed}
    filtered['updatedAt'] = datetime.now().isoformat()

    if Config.DEMO_MODE:
        demo_medicines[medicine_id].update(filtered)
        return {'success': True, 'medicine': demo_medicines[medicine_id]}

    try:
        get_db().collection('medicines').document(medicine_id).update(filtered)
        return {'success': True}
    except Exception as e:
        return {'success': False, 'error': f'Update failed: {str(e)}'}


def delete_medicine(medicine_id, user_id):
    """Delete a medicine with ownership check."""
    existing = get_medicine_by_id(medicine_id, user_id)
    if not existing:
        return {'success': False, 'error': 'Medicine not found'}

    if Config.DEMO_MODE:
        del demo_medicines[medicine_id]
        return {'success': True}

    try:
        get_db().collection('medicines').document(medicine_id).delete()
        return {'success': True}
    except Exception as e:
        return {'success': False, 'error': f'Delete failed: {str(e)}'}


def search_medicine_names(query):
    """Search common medicine names for autocomplete."""
    if not query or len(query) < 2:
        return []
    query_lower = query.lower()
    return [n for n in COMMON_MEDICINES if query_lower in n.lower()][:10]


# ╔══════════════════════════════════════════════════════════════════╗
# ║                  REMINDER SERVICE                                ║
# ╚══════════════════════════════════════════════════════════════════╝

def _record_action(user_id, medicine_id, medicine_name, scheduled_time, action):
    """Record a medicine action (taken/skipped) in history."""
    history_id = str(uuid.uuid4())[:12]
    today = date.today().isoformat()
    now = datetime.now()

    record = {
        'historyId': history_id, 'userId': user_id,
        'medicineId': medicine_id, 'medicineName': medicine_name,
        'scheduledTime': scheduled_time, 'actionTime': now.isoformat(),
        'action': action, 'date': today, 'timestamp': now.timestamp()
    }

    if Config.DEMO_MODE:
        demo_history[history_id] = record
        return {'success': True, 'historyId': history_id}

    try:
        get_db().collection('history').document(history_id).set(record)
        return {'success': True, 'historyId': history_id}
    except Exception as e:
        return {'success': False, 'error': f'Failed to record: {str(e)}'}


def mark_as_taken(user_id, medicine_id, medicine_name, scheduled_time):
    """Record that a medicine was taken."""
    return _record_action(user_id, medicine_id, medicine_name, scheduled_time, 'taken')


def mark_as_skipped(user_id, medicine_id, medicine_name, scheduled_time):
    """Record that a medicine was skipped."""
    return _record_action(user_id, medicine_id, medicine_name, scheduled_time, 'skipped')


def snooze_reminder(user_id, medicine_id, scheduled_time, minutes=10):
    """Snooze a reminder for specified minutes."""
    snooze_until = datetime.now() + timedelta(minutes=minutes)
    snooze_key = f"{medicine_id}_{scheduled_time}_{date.today().isoformat()}"

    if Config.DEMO_MODE:
        demo_snoozes[snooze_key] = {
            'userId': user_id, 'medicineId': medicine_id,
            'originalTime': scheduled_time,
            'snoozeUntil': snooze_until.isoformat(),
            'date': date.today().isoformat()
        }
    else:
        try:
            get_db().collection('snoozes').document(snooze_key).set({
                'userId': user_id, 'medicineId': medicine_id,
                'originalTime': scheduled_time,
                'snoozeUntil': snooze_until.isoformat(),
                'date': date.today().isoformat()
            })
        except Exception as e:
            return {'success': False, 'error': str(e)}

    return {
        'success': True,
        'snoozeUntil': snooze_until.strftime('%H:%M'),
        'message': f'Snoozed for {minutes} minutes'
    }


def get_today_reminder_status(user_id):
    """Get status of all reminders for today."""
    today = date.today().isoformat()
    status_map = {}

    if Config.DEMO_MODE:
        for record in demo_history.values():
            if record['userId'] == user_id and record['date'] == today:
                key = f"{record['medicineId']}_{record['scheduledTime']}"
                status_map[key] = record['action']

        for key, snooze in demo_snoozes.items():
            if snooze['userId'] == user_id and snooze['date'] == today:
                med_key = f"{snooze['medicineId']}_{snooze['originalTime']}"
                if med_key not in status_map:
                    if datetime.fromisoformat(snooze['snoozeUntil']) > datetime.now():
                        status_map[med_key] = 'snoozed'
    else:
        try:
            db_client = get_db()
            docs = db_client.collection('history') \
                .where('userId', '==', user_id) \
                .where('date', '==', today).stream()
            for doc in docs:
                d = doc.to_dict()
                key = f"{d['medicineId']}_{d['scheduledTime']}"
                status_map[key] = d['action']

            snooze_docs = db_client.collection('snoozes') \
                .where('userId', '==', user_id) \
                .where('date', '==', today).stream()
            for doc in snooze_docs:
                d = doc.to_dict()
                mk = f"{d['medicineId']}_{d['originalTime']}"
                if mk not in status_map:
                    if datetime.fromisoformat(d['snoozeUntil']) > datetime.now():
                        status_map[mk] = 'snoozed'
        except Exception:
            pass

    return status_map


def get_history(user_id, start_date=None, end_date=None, action_filter=None):
    """Get medicine history records with optional filters."""
    if Config.DEMO_MODE:
        records = [r for r in demo_history.values() if r['userId'] == user_id]
        if start_date:
            records = [r for r in records if r['date'] >= start_date]
        if end_date:
            records = [r for r in records if r['date'] <= end_date]
        if action_filter and action_filter != 'all':
            records = [r for r in records if r['action'] == action_filter]
        records.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
        return records

    try:
        db_client = get_db()
        query = db_client.collection('history').where('userId', '==', user_id)
        if start_date:
            query = query.where('date', '>=', start_date)
        if end_date:
            query = query.where('date', '<=', end_date)
        if action_filter and action_filter != 'all':
            query = query.where('action', '==', action_filter)
        docs = query.order_by('timestamp', direction='DESCENDING').stream()
        return [doc.to_dict() for doc in docs]
    except Exception:
        return []


# ╔══════════════════════════════════════════════════════════════════╗
# ║                  ADHERENCE SERVICE                               ║
# ╚══════════════════════════════════════════════════════════════════╝

def _get_records_in_range(user_id, start_date, end_date):
    """Fetch history records within a date range."""
    if Config.DEMO_MODE:
        return [
            r for r in demo_history.values()
            if r['userId'] == user_id and r['date'] >= start_date and r['date'] <= end_date
        ]
    try:
        docs = get_db().collection('history') \
            .where('userId', '==', user_id) \
            .where('date', '>=', start_date) \
            .where('date', '<=', end_date).stream()
        return [doc.to_dict() for doc in docs]
    except Exception:
        return []


def calculate_adherence(user_id, days=7):
    """Calculate overall adherence percentage."""
    end = date.today()
    start = end - timedelta(days=days - 1)
    records = _get_records_in_range(user_id, start.isoformat(), end.isoformat())

    taken = sum(1 for r in records if r['action'] == 'taken')
    skipped = sum(1 for r in records if r['action'] == 'skipped')
    total = taken + skipped
    percentage = round((taken / total) * 100, 1) if total > 0 else 0

    return {'percentage': percentage, 'taken': taken, 'skipped': skipped, 'total': total}


def get_daily_report(user_id, target_date=None):
    """Get adherence report for a specific day."""
    if not target_date:
        target_date = date.today().isoformat()
    records = _get_records_in_range(user_id, target_date, target_date)
    taken = sum(1 for r in records if r['action'] == 'taken')
    skipped = sum(1 for r in records if r['action'] == 'skipped')
    total = taken + skipped
    pct = round((taken / total) * 100, 1) if total > 0 else 0
    return {'date': target_date, 'taken': taken, 'skipped': skipped,
            'total': total, 'percentage': pct, 'medicines': records}


def get_weekly_report(user_id):
    """Get adherence data for the last 7 days."""
    end = date.today()
    start = end - timedelta(days=6)
    records = _get_records_in_range(user_id, start.isoformat(), end.isoformat())

    daily = defaultdict(lambda: {'taken': 0, 'skipped': 0})
    for r in records:
        daily[r['date']]['taken' if r['action'] == 'taken' else 'skipped'] += 1

    labels, taken_counts, skipped_counts, percentages = [], [], [], []
    current = start
    while current <= end:
        ds = current.isoformat()
        d = daily.get(ds, {'taken': 0, 'skipped': 0})
        t = d['taken'] + d['skipped']
        labels.append(current.strftime('%a'))
        taken_counts.append(d['taken'])
        skipped_counts.append(d['skipped'])
        percentages.append(round((d['taken'] / t) * 100, 1) if t > 0 else 0)
        current += timedelta(days=1)

    total_t = sum(taken_counts)
    total_all = total_t + sum(skipped_counts)
    overall = round((total_t / total_all) * 100, 1) if total_all > 0 else 0

    return {'labels': labels, 'taken': taken_counts, 'skipped': skipped_counts,
            'percentages': percentages, 'overall': overall}


def get_monthly_report(user_id):
    """Get adherence data for the last 30 days."""
    end = date.today()
    start = end - timedelta(days=29)
    records = _get_records_in_range(user_id, start.isoformat(), end.isoformat())

    daily = defaultdict(lambda: {'taken': 0, 'skipped': 0})
    for r in records:
        daily[r['date']]['taken' if r['action'] == 'taken' else 'skipped'] += 1

    labels, taken_counts, skipped_counts, percentages = [], [], [], []
    current = start
    while current <= end:
        ds = current.isoformat()
        d = daily.get(ds, {'taken': 0, 'skipped': 0})
        t = d['taken'] + d['skipped']
        labels.append(current.strftime('%d %b'))
        taken_counts.append(d['taken'])
        skipped_counts.append(d['skipped'])
        percentages.append(round((d['taken'] / t) * 100, 1) if t > 0 else 0)
        current += timedelta(days=1)

    total_t = sum(taken_counts)
    total_all = total_t + sum(skipped_counts)
    overall = round((total_t / total_all) * 100, 1) if total_all > 0 else 0

    # Weekly breakdown
    breakdown = []
    for i in range(0, 30, 7):
        wt = sum(taken_counts[i:i + 7])
        ws = sum(skipped_counts[i:i + 7])
        wa = wt + ws
        breakdown.append({
            'week': f'Week {len(breakdown) + 1}',
            'taken': wt, 'skipped': ws,
            'percentage': round((wt / wa) * 100, 1) if wa > 0 else 0
        })

    return {'labels': labels, 'taken': taken_counts, 'skipped': skipped_counts,
            'percentages': percentages, 'overall': overall, 'weeklyBreakdown': breakdown}


def get_missed_stats(user_id):
    """Get statistics about missed/skipped medicines."""
    end = date.today()
    start = end - timedelta(days=29)
    records = _get_records_in_range(user_id, start.isoformat(), end.isoformat())
    skipped = [r for r in records if r['action'] == 'skipped']

    medicine_counts = defaultdict(int)
    for r in skipped:
        medicine_counts[r.get('medicineName', 'Unknown')] += 1

    most_missed = sorted(
        [{'medicineName': n, 'count': c} for n, c in medicine_counts.items()],
        key=lambda x: x['count'], reverse=True
    )[:5]

    day_counts = defaultdict(int)
    for r in skipped:
        try:
            d = datetime.fromisoformat(r['date'])
            day_counts[d.strftime('%A')] += 1
        except (ValueError, KeyError):
            pass

    return {'totalMissed': len(skipped), 'mostMissed': most_missed,
            'missedByDay': dict(day_counts)}


# ╔══════════════════════════════════════════════════════════════════╗
# ║                  FLASK ROUTE BLUEPRINTS                          ║
# ╚══════════════════════════════════════════════════════════════════╝

# ── Auth Routes ────────────────────────────────────────────────────
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login')
def login_page():
    if 'user_id' in session:
        return redirect(url_for('main.dashboard_page'))
    return render_template('index.html')


@auth_bp.route('/signup')
def signup_page():
    if 'user_id' in session:
        return redirect(url_for('main.dashboard_page'))
    return render_template('signup.html')


@auth_bp.route('/forgot-password')
def forgot_password_page():
    return render_template('forgot_password.html')


@auth_bp.route('/profile')
def profile_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('profile.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login_page'))


@auth_bp.route('/api/auth/signup', methods=['POST'])
def api_signup():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    result = create_user(email, password, name)
    if result['success']:
        session['user_id'] = result['uid']
        session['user_name'] = name
        session['user_email'] = email
        session.permanent = True
        return jsonify(result), 201
    return jsonify(result), 400


@auth_bp.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    result = login_user(email, password)
    if result['success']:
        session['user_id'] = result['uid']
        session['user_name'] = result['user'].get('name', '')
        session['user_email'] = email
        session.permanent = True
        return jsonify(result), 200
    return jsonify(result), 401


@auth_bp.route('/api/auth/forgot-password', methods=['POST'])
def api_forgot_password():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400
    email = data.get('email', '').strip().lower()
    result = send_password_reset(email)
    return jsonify(result), 200 if result['success'] else 400


@auth_bp.route('/api/auth/profile', methods=['GET'])
def api_get_profile():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    profile = get_user_profile(session['user_id'])
    if profile:
        return jsonify({'success': True, 'profile': profile}), 200
    return jsonify({'success': True, 'profile': {
        'uid': session['user_id'], 'name': session.get('user_name', ''),
        'email': session.get('user_email', ''),
        'emergencyContacts': [], 'preferences': {'theme': 'light'}
    }}), 200


@auth_bp.route('/api/auth/profile', methods=['PUT'])
def api_update_profile():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400
    result = update_user_profile(session['user_id'], data)
    if result.get('success') and 'name' in data:
        session['user_name'] = data['name']
    return jsonify(result), 200 if result['success'] else 400


@auth_bp.route('/api/auth/check', methods=['GET'])
def api_check_auth():
    if 'user_id' in session:
        return jsonify({'authenticated': True, 'user': {
            'uid': session['user_id'],
            'name': session.get('user_name', ''),
            'email': session.get('user_email', '')
        }}), 200
    return jsonify({'authenticated': False}), 200


# ── Medicine Routes ────────────────────────────────────────────────
medicine_bp = Blueprint('medicines', __name__)


@medicine_bp.route('/medicines')
def medicines_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('medicines.html')


@medicine_bp.route('/medicines/add')
def add_medicine_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('add_medicine.html')


@medicine_bp.route('/medicines/edit/<medicine_id>')
def edit_medicine_page(medicine_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('add_medicine.html', edit_id=medicine_id)


@medicine_bp.route('/api/medicines', methods=['GET'])
def api_get_medicines():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    medicines = get_all_medicines(session['user_id'])
    return jsonify({'success': True, 'medicines': medicines}), 200


@medicine_bp.route('/api/medicines', methods=['POST'])
def api_add_medicine():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400
    result = add_medicine(session['user_id'], data)
    return jsonify(result), 201 if result['success'] else 400


@medicine_bp.route('/api/medicines/<medicine_id>', methods=['GET'])
def api_get_medicine(medicine_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    medicine = get_medicine_by_id(medicine_id, session['user_id'])
    if medicine:
        return jsonify({'success': True, 'medicine': medicine}), 200
    return jsonify({'success': False, 'error': 'Medicine not found'}), 404


@medicine_bp.route('/api/medicines/<medicine_id>', methods=['PUT'])
def api_update_medicine(medicine_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400
    result = update_medicine(medicine_id, session['user_id'], data)
    return jsonify(result), 200 if result['success'] else 400


@medicine_bp.route('/api/medicines/<medicine_id>', methods=['DELETE'])
def api_delete_medicine(medicine_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    result = delete_medicine(medicine_id, session['user_id'])
    return jsonify(result), 200 if result['success'] else 404


@medicine_bp.route('/api/medicines/today', methods=['GET'])
def api_get_todays_medicines():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    medicines = get_todays_medicines(session['user_id'])
    return jsonify({'success': True, 'medicines': medicines}), 200


@medicine_bp.route('/api/medicines/search', methods=['GET'])
def api_search_medicines():
    query = request.args.get('q', '').strip()
    suggestions = search_medicine_names(query)
    return jsonify({'success': True, 'suggestions': suggestions}), 200


# ── Reminder Routes ────────────────────────────────────────────────
reminder_bp = Blueprint('reminders', __name__)


@reminder_bp.route('/api/reminders/status', methods=['GET'])
def api_reminder_status():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    status = get_today_reminder_status(session['user_id'])
    return jsonify({'success': True, 'status': status}), 200


@reminder_bp.route('/api/reminders/taken', methods=['POST'])
def api_mark_taken():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400
    mid = data.get('medicineId')
    mname = data.get('medicineName', '')
    stime = data.get('scheduledTime', '')
    if not mid or not stime:
        return jsonify({'success': False, 'error': 'medicineId and scheduledTime required'}), 400
    result = mark_as_taken(session['user_id'], mid, mname, stime)
    return jsonify(result), 200 if result['success'] else 400


@reminder_bp.route('/api/reminders/skipped', methods=['POST'])
def api_mark_skipped():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400
    mid = data.get('medicineId')
    mname = data.get('medicineName', '')
    stime = data.get('scheduledTime', '')
    if not mid or not stime:
        return jsonify({'success': False, 'error': 'medicineId and scheduledTime required'}), 400
    result = mark_as_skipped(session['user_id'], mid, mname, stime)
    return jsonify(result), 200 if result['success'] else 400


@reminder_bp.route('/api/reminders/snooze', methods=['POST'])
def api_snooze():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400
    mid = data.get('medicineId')
    stime = data.get('scheduledTime', '')
    if not mid or not stime:
        return jsonify({'success': False, 'error': 'medicineId and scheduledTime required'}), 400
    result = snooze_reminder(session['user_id'], mid, stime, minutes=10)
    return jsonify(result), 200 if result['success'] else 400


# ── History & Adherence Routes ─────────────────────────────────────
history_bp = Blueprint('history', __name__)


@history_bp.route('/history')
def history_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('history.html')


@history_bp.route('/adherence')
def adherence_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('adherence.html')


@history_bp.route('/api/history', methods=['GET'])
def api_get_history():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    start_date = request.args.get('startDate')
    end_date = request.args.get('endDate')
    action_filter = request.args.get('action', 'all')
    records = get_history(session['user_id'], start_date, end_date, action_filter)
    return jsonify({'success': True, 'history': records}), 200


@history_bp.route('/api/adherence/overview', methods=['GET'])
def api_adherence_overview():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    days = request.args.get('days', 7, type=int)
    adherence = calculate_adherence(session['user_id'], days)
    return jsonify({'success': True, 'adherence': adherence}), 200


@history_bp.route('/api/adherence/daily', methods=['GET'])
def api_daily_report():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    target_date = request.args.get('date')
    report = get_daily_report(session['user_id'], target_date)
    return jsonify({'success': True, 'report': report}), 200


@history_bp.route('/api/adherence/weekly', methods=['GET'])
def api_weekly_report():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    report = get_weekly_report(session['user_id'])
    return jsonify({'success': True, 'report': report}), 200


@history_bp.route('/api/adherence/monthly', methods=['GET'])
def api_monthly_report():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    report = get_monthly_report(session['user_id'])
    return jsonify({'success': True, 'report': report}), 200


@history_bp.route('/api/adherence/missed', methods=['GET'])
def api_missed_stats():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    stats = get_missed_stats(session['user_id'])
    return jsonify({'success': True, 'stats': stats}), 200


# ── Extras Routes (Water, Contacts, Tips) ──────────────────────────
extras_bp = Blueprint('extras', __name__)


@extras_bp.route('/extras')
def extras_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('extras.html')


@extras_bp.route('/api/water', methods=['GET'])
def api_get_water():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    today = date.today().isoformat()
    uid = session['user_id']
    key = f"{today}_{uid}"

    if Config.DEMO_MODE:
        data = demo_water.get(key, {'glasses': 0, 'goal': 8})
        return jsonify({'success': True, 'water': data}), 200
    try:
        doc = get_db().collection('waterIntake').document(key).get()
        if doc.exists:
            return jsonify({'success': True, 'water': doc.to_dict()}), 200
        return jsonify({'success': True, 'water': {'glasses': 0, 'goal': 8}}), 200
    except Exception:
        return jsonify({'success': True, 'water': {'glasses': 0, 'goal': 8}}), 200


@extras_bp.route('/api/water', methods=['POST'])
def api_update_water():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    today = date.today().isoformat()
    uid = session['user_id']
    key = f"{today}_{uid}"

    if Config.DEMO_MODE:
        current = demo_water.get(key, {'glasses': 0, 'goal': 8})
    else:
        try:
            doc = get_db().collection('waterIntake').document(key).get()
            current = doc.to_dict() if doc.exists else {'glasses': 0, 'goal': 8}
        except Exception:
            current = {'glasses': 0, 'goal': 8}

    action = data.get('action')
    if action == 'add':
        current['glasses'] = min(current['glasses'] + 1, 20)
    elif action == 'remove':
        current['glasses'] = max(current['glasses'] - 1, 0)
    elif 'glasses' in data:
        current['glasses'] = max(0, min(int(data['glasses']), 20))

    if 'goal' in data:
        current['goal'] = max(1, min(int(data['goal']), 20))

    current['userId'] = uid
    current['date'] = today

    if Config.DEMO_MODE:
        demo_water[key] = current
    else:
        try:
            get_db().collection('waterIntake').document(key).set(current)
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500

    return jsonify({'success': True, 'water': current}), 200


@extras_bp.route('/api/emergency-contacts', methods=['GET'])
def api_get_contacts():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    profile = get_user_profile(session['user_id'])
    contacts = profile.get('emergencyContacts', []) if profile else []
    return jsonify({'success': True, 'contacts': contacts}), 200


@extras_bp.route('/api/emergency-contacts', methods=['POST'])
def api_save_contacts():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400
    contacts = data.get('contacts', [])
    result = update_user_profile(session['user_id'], {'emergencyContacts': contacts})
    return jsonify(result), 200 if result['success'] else 400


@extras_bp.route('/api/health-tips', methods=['GET'])
def api_health_tips():
    today = date.today()
    seed = today.toordinal()
    rng = random.Random(seed)
    tips = rng.sample(Config.HEALTH_TIPS, min(3, len(Config.HEALTH_TIPS)))
    return jsonify({'success': True, 'tips': tips}), 200


# ╔══════════════════════════════════════════════════════════════════╗
# ║                  FLASK APPLICATION FACTORY                       ║
# ╚══════════════════════════════════════════════════════════════════╝

def create_app():
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder='templates',
        static_folder='static',
        static_url_path='/static'
    )

    app.config.from_object(Config)
    app.secret_key = Config.SECRET_KEY

    # Register all blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(medicine_bp)
    app.register_blueprint(reminder_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(extras_bp)

    # Main blueprint for dashboard
    main_bp = Blueprint('main', __name__)

    @main_bp.route('/dashboard')
    def dashboard_page():
        if 'user_id' not in session:
            return redirect(url_for('auth.login_page'))
        return render_template('dashboard.html')

    app.register_blueprint(main_bp)

    # Root route
    @app.route('/')
    def index():
        if 'user_id' in session:
            return redirect(url_for('main.dashboard_page'))
        return redirect(url_for('auth.login_page'))

    # Template context processor - inject globals into all templates
    @app.context_processor
    def inject_globals():
        return {
            'app_name': Config.APP_NAME,
            'app_version': Config.APP_VERSION,
            'user_name': session.get('user_name', ''),
            'user_email': session.get('user_email', ''),
            'user_id': session.get('user_id', ''),
            'is_authenticated': 'user_id' in session,
            'firebase_config': Config.FIREBASE_CONFIG,
            'demo_mode': Config.DEMO_MODE
        }

    # Error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        if 'user_id' in session:
            return render_template('dashboard.html'), 404
        return redirect(url_for('auth.login_page'))

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({'success': False, 'error': 'Internal server error'}), 500

    # Firebase config API
    @app.route('/api/firebase-config')
    def firebase_config_api():
        return jsonify(Config.FIREBASE_CONFIG)

    return app


# ╔══════════════════════════════════════════════════════════════════╗
# ║                  APPLICATION ENTRY POINT                         ║
# ╚══════════════════════════════════════════════════════════════════╝

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"""
    ===================================================
                                                       
      MediTrack v{Config.APP_VERSION}                          
      Medicine Reminder & Adherence App                
                                                       
      URL:  http://localhost:{port}                      
      Mode: {'DEMO (in-memory)' if Config.DEMO_MODE else 'FIREBASE'}     
                                                       
    ===================================================
    """)
    app.run(host='0.0.0.0', port=port, debug=Config.DEBUG)
