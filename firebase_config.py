"""
MediTrack - Firebase Configuration & Initialization
Initializes Firebase Admin SDK for server-side operations.
Provides Firestore database client and Auth instances.
"""

import os
from config import Config

# Try importing firebase_admin (optional dependency for demo mode)
try:
    import firebase_admin
    from firebase_admin import credentials, firestore, auth as firebase_auth
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    firebase_admin = None
    firebase_auth = None


def initialize_firebase():
    """
    Initialize Firebase Admin SDK with service account credentials.
    Returns Firestore client instance.
    
    In DEMO_MODE, returns None (app uses local storage instead).
    """
    if Config.DEMO_MODE:
        print("🔔 MediTrack running in DEMO MODE (no Firebase connection)")
        print("   Set DEMO_MODE=False in config.py after configuring Firebase")
        return None

    if not FIREBASE_AVAILABLE:
        print("⚠️  firebase-admin package not installed")
        print("   Install with: pip install firebase-admin")
        print("   Falling back to DEMO MODE...")
        return None

    try:
        # Check if Firebase app is already initialized
        if not firebase_admin._apps:
            cred_path = Config.FIREBASE_CREDENTIALS_PATH

            if not os.path.exists(cred_path):
                print(f"⚠️  Firebase credentials file not found: {cred_path}")
                print("   Please download serviceAccountKey.json from Firebase Console")
                print("   Falling back to DEMO MODE...")
                return None

            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            print("✅ Firebase Admin SDK initialized successfully")

        # Return Firestore client
        db = firestore.client()
        return db

    except Exception as e:
        print(f"❌ Firebase initialization error: {e}")
        print("   Falling back to DEMO MODE...")
        return None


# Initialize Firebase and get database client
db = initialize_firebase()


def get_db():
    """Get the Firestore database client instance."""
    return db


def get_auth():
    """Get Firebase Auth instance for user management."""
    if Config.DEMO_MODE or db is None:
        return None
    return firebase_auth
