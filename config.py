"""
MediTrack - Application Configuration
Contains all configuration settings for Flask and Firebase.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class for MediTrack application."""

    # ── Flask Settings ──────────────────────────────────────────────
    SECRET_KEY = os.getenv('SECRET_KEY', 'meditrack-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

    # ── Firebase Settings ───────────────────────────────────────────
    # Path to Firebase service account credentials JSON file
    FIREBASE_CREDENTIALS_PATH = os.getenv(
        'FIREBASE_CREDENTIALS_PATH',
        'serviceAccountKey.json'
    )

    # Firebase Web API Key (from Firebase Console → Project Settings)
    # Required for Firebase Auth REST API (email/password sign-in)
    FIREBASE_API_KEY = os.getenv('FIREBASE_API_KEY', 'YOUR_FIREBASE_API_KEY')

    # Firebase project configuration (for client-side SDK)
    FIREBASE_CONFIG = {
        'apiKey': os.getenv('FIREBASE_API_KEY', 'YOUR_FIREBASE_API_KEY'),
        'authDomain': os.getenv('FIREBASE_AUTH_DOMAIN', 'your-project.firebaseapp.com'),
        'projectId': os.getenv('FIREBASE_PROJECT_ID', 'your-project-id'),
        'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET', 'your-project.appspot.com'),
        'messagingSenderId': os.getenv('FIREBASE_MESSAGING_SENDER_ID', '000000000000'),
        'appId': os.getenv('FIREBASE_APP_ID', '1:000000000000:web:0000000000000000'),
        'vapidKey': os.getenv('FIREBASE_VAPID_KEY', 'YOUR_VAPID_KEY')
    }

    # ── Session Settings ────────────────────────────────────────────
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 86400  # 24 hours in seconds

    # ── Application Settings ────────────────────────────────────────
    APP_NAME = 'MediTrack'
    APP_VERSION = '1.0.0'

    # Demo mode: when True, uses local in-memory storage instead of Firebase
    # Set to False once Firebase is configured
    DEMO_MODE = os.getenv('DEMO_MODE', 'True').lower() == 'true'

    # ── Health Tips ─────────────────────────────────────────────────
    HEALTH_TIPS = [
        "💧 Drink at least 8 glasses of water daily to stay hydrated.",
        "🏃 Regular exercise for 30 minutes can improve your heart health.",
        "😴 Aim for 7-9 hours of quality sleep every night.",
        "🥗 Include more fruits and vegetables in your daily diet.",
        "💊 Always take medicines at the same time for better effectiveness.",
        "🧘 Practice deep breathing for 5 minutes to reduce stress.",
        "🚶 Take a short walk after meals to aid digestion.",
        "🍎 An apple a day keeps the doctor away - eat seasonal fruits!",
        "☀️ Get 15 minutes of sunlight daily for Vitamin D.",
        "🫀 Monitor your blood pressure regularly if you're on medication.",
        "🦷 Brush twice daily and floss for better oral health.",
        "👁️ Follow the 20-20-20 rule to reduce eye strain from screens.",
        "🧠 Keep your brain active with puzzles and reading.",
        "🫁 Avoid smoking and exposure to secondhand smoke.",
        "🤲 Wash your hands frequently to prevent infections.",
        "📋 Keep a health journal to track your symptoms and progress.",
        "🥛 Include calcium-rich foods for stronger bones.",
        "💤 Avoid screens 30 minutes before bedtime for better sleep.",
        "🏥 Schedule regular health checkups every 6 months.",
        "🌿 Herbal teas like chamomile can help with relaxation.",
        "🍌 Eating bananas can help maintain healthy blood pressure.",
        "🧂 Reduce salt intake to less than 5 grams per day.",
        "🥜 A handful of nuts daily provides essential healthy fats.",
        "🚰 Set water reminders just like medicine reminders!",
        "🫶 Laughter is the best medicine - stay happy and positive!",
        "🥦 Broccoli is a superfood packed with vitamins and minerals.",
        "🎯 Set realistic health goals and track your progress.",
        "🤝 Stay socially connected for better mental health.",
        "📱 Use health apps to stay on track with your wellness goals.",
        "🌙 A consistent bedtime routine improves sleep quality."
    ]
