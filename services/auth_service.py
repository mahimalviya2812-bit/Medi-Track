"""
MediTrack - Authentication Service
Handles user registration, login, password reset, and profile management.
Supports both Firebase Auth and Demo Mode (in-memory storage).
"""

import uuid
import hashlib
import requests
from datetime import datetime
from config import Config
from firebase_config import get_db, get_auth


# ── Demo Mode Storage ──────────────────────────────────────────────
# In-memory user storage for demo/development without Firebase
demo_users = {}


def _hash_password(password):
    """Simple password hashing for demo mode (NOT for production)."""
    return hashlib.sha256(password.encode()).hexdigest()


# ── User Registration ──────────────────────────────────────────────
def create_user(email, password, name):
    """
    Create a new user account.
    
    Args:
        email (str): User's email address
        password (str): User's password (min 6 characters)
        name (str): User's display name
    
    Returns:
        dict: {'success': True, 'uid': str, 'token': str} on success
              {'success': False, 'error': str} on failure
    """
    # Input validation
    if not email or not password or not name:
        return {'success': False, 'error': 'All fields are required'}
    
    if len(password) < 6:
        return {'success': False, 'error': 'Password must be at least 6 characters'}
    
    if '@' not in email or '.' not in email:
        return {'success': False, 'error': 'Please enter a valid email address'}

    if Config.DEMO_MODE:
        return _create_user_demo(email, password, name)
    else:
        return _create_user_firebase(email, password, name)


def _create_user_demo(email, password, name):
    """Create user in demo mode (in-memory storage)."""
    # Check if email already exists
    for user in demo_users.values():
        if user['email'] == email:
            return {'success': False, 'error': 'Email already registered'}

    uid = str(uuid.uuid4())[:8]
    demo_users[uid] = {
        'uid': uid,
        'name': name,
        'email': email,
        'password': _hash_password(password),
        'createdAt': datetime.now().isoformat(),
        'emergencyContacts': [],
        'preferences': {'theme': 'light'}
    }

    return {
        'success': True,
        'uid': uid,
        'token': f'demo-token-{uid}',
        'user': {
            'uid': uid,
            'name': name,
            'email': email
        }
    }


def _create_user_firebase(email, password, name):
    """Create user using Firebase Auth and store profile in Firestore."""
    try:
        auth = get_auth()
        db = get_db()

        # Create user in Firebase Auth
        user_record = auth.create_user(
            email=email,
            password=password,
            display_name=name
        )

        # Store user profile in Firestore
        user_data = {
            'uid': user_record.uid,
            'name': name,
            'email': email,
            'createdAt': datetime.now().isoformat(),
            'emergencyContacts': [],
            'preferences': {'theme': 'light'}
        }
        db.collection('users').document(user_record.uid).set(user_data)

        # Sign in to get ID token via REST API
        sign_in_result = _sign_in_with_email(email, password)
        if sign_in_result['success']:
            return {
                'success': True,
                'uid': user_record.uid,
                'token': sign_in_result['token'],
                'user': {
                    'uid': user_record.uid,
                    'name': name,
                    'email': email
                }
            }

        return {
            'success': True,
            'uid': user_record.uid,
            'token': '',
            'user': user_data
        }

    except Exception as e:
        error_msg = str(e)
        if 'EMAIL_EXISTS' in error_msg:
            return {'success': False, 'error': 'Email already registered'}
        return {'success': False, 'error': f'Registration failed: {error_msg}'}


# ── User Login ─────────────────────────────────────────────────────
def login_user(email, password):
    """
    Authenticate user with email and password.
    
    Args:
        email (str): User's email address
        password (str): User's password
    
    Returns:
        dict: {'success': True, 'uid': str, 'token': str, 'user': dict}
              {'success': False, 'error': str}
    """
    if not email or not password:
        return {'success': False, 'error': 'Email and password are required'}

    if Config.DEMO_MODE:
        return _login_user_demo(email, password)
    else:
        return _sign_in_with_email(email, password)


def _login_user_demo(email, password):
    """Login user in demo mode."""
    hashed = _hash_password(password)

    for uid, user in demo_users.items():
        if user['email'] == email and user['password'] == hashed:
            return {
                'success': True,
                'uid': uid,
                'token': f'demo-token-{uid}',
                'user': {
                    'uid': uid,
                    'name': user['name'],
                    'email': user['email']
                }
            }

    return {'success': False, 'error': 'Invalid email or password'}


def _sign_in_with_email(email, password):
    """Sign in using Firebase Auth REST API to get ID token."""
    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={Config.FIREBASE_API_KEY}"
        payload = {
            'email': email,
            'password': password,
            'returnSecureToken': True
        }
        response = requests.post(url, json=payload, timeout=10)
        data = response.json()

        if response.status_code == 200:
            return {
                'success': True,
                'uid': data['localId'],
                'token': data['idToken'],
                'user': {
                    'uid': data['localId'],
                    'email': data['email'],
                    'name': data.get('displayName', '')
                }
            }
        else:
            error_msg = data.get('error', {}).get('message', 'Login failed')
            if 'INVALID_PASSWORD' in error_msg or 'EMAIL_NOT_FOUND' in error_msg:
                return {'success': False, 'error': 'Invalid email or password'}
            return {'success': False, 'error': error_msg}

    except requests.exceptions.Timeout:
        return {'success': False, 'error': 'Connection timeout. Please try again.'}
    except Exception as e:
        return {'success': False, 'error': f'Login failed: {str(e)}'}


# ── Password Reset ─────────────────────────────────────────────────
def send_password_reset(email):
    """
    Send password reset email to user.
    
    Args:
        email (str): User's registered email address
    
    Returns:
        dict: {'success': True} or {'success': False, 'error': str}
    """
    if not email:
        return {'success': False, 'error': 'Email is required'}

    if Config.DEMO_MODE:
        # In demo mode, just confirm (no actual email sent)
        for user in demo_users.values():
            if user['email'] == email:
                return {'success': True, 'message': 'Password reset link sent (demo mode)'}
        return {'success': False, 'error': 'Email not found'}

    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={Config.FIREBASE_API_KEY}"
        payload = {
            'requestType': 'PASSWORD_RESET',
            'email': email
        }
        response = requests.post(url, json=payload, timeout=10)

        if response.status_code == 200:
            return {'success': True, 'message': 'Password reset email sent successfully'}
        else:
            return {'success': False, 'error': 'Failed to send reset email. Please check your email address.'}

    except Exception as e:
        return {'success': False, 'error': f'Error: {str(e)}'}


# ── User Profile ───────────────────────────────────────────────────
def get_user_profile(uid):
    """
    Retrieve user profile data.
    
    Args:
        uid (str): User's unique identifier
    
    Returns:
        dict: User profile data or None
    """
    if Config.DEMO_MODE:
        user = demo_users.get(uid)
        if user:
            # Return profile without password
            return {k: v for k, v in user.items() if k != 'password'}
        return None

    try:
        db = get_db()
        doc = db.collection('users').document(uid).get()
        if doc.exists:
            return doc.to_dict()
        return None
    except Exception as e:
        print(f"Error fetching profile: {e}")
        return None


def update_user_profile(uid, data):
    """
    Update user profile fields.
    
    Args:
        uid (str): User's unique identifier
        data (dict): Fields to update (name, emergencyContacts, preferences)
    
    Returns:
        dict: {'success': True} or {'success': False, 'error': str}
    """
    # Only allow specific fields to be updated
    allowed_fields = {'name', 'emergencyContacts', 'preferences'}
    filtered_data = {k: v for k, v in data.items() if k in allowed_fields}

    if not filtered_data:
        return {'success': False, 'error': 'No valid fields to update'}

    if Config.DEMO_MODE:
        if uid in demo_users:
            demo_users[uid].update(filtered_data)
            return {'success': True}
        return {'success': False, 'error': 'User not found'}

    try:
        db = get_db()
        db.collection('users').document(uid).update(filtered_data)
        return {'success': True}
    except Exception as e:
        return {'success': False, 'error': f'Update failed: {str(e)}'}
