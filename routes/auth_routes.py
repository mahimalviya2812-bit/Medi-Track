"""
MediTrack - Authentication Routes
Handles login, signup, forgot password pages and API endpoints.
"""

from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for
from services.auth_service import (
    create_user, login_user, send_password_reset,
    get_user_profile, update_user_profile
)

# Create blueprint for auth routes
auth_bp = Blueprint('auth', __name__)


# ── Page Routes ────────────────────────────────────────────────────

@auth_bp.route('/login')
def login_page():
    """Serve the login page."""
    if 'user_id' in session:
        return redirect(url_for('main.dashboard_page'))
    return render_template('index.html')


@auth_bp.route('/signup')
def signup_page():
    """Serve the signup/registration page."""
    if 'user_id' in session:
        return redirect(url_for('main.dashboard_page'))
    return render_template('signup.html')


@auth_bp.route('/forgot-password')
def forgot_password_page():
    """Serve the forgot password page."""
    return render_template('forgot_password.html')


@auth_bp.route('/profile')
def profile_page():
    """Serve the user profile page (requires authentication)."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('profile.html')


@auth_bp.route('/logout')
def logout():
    """Clear user session and redirect to login."""
    session.clear()
    return redirect(url_for('auth.login_page'))


# ── API Routes ─────────────────────────────────────────────────────

@auth_bp.route('/api/auth/signup', methods=['POST'])
def api_signup():
    """
    Register a new user account.
    
    Request Body:
        { "name": str, "email": str, "password": str }
    
    Returns:
        201: { "success": true, "uid": str, "user": {...} }
        400: { "success": false, "error": str }
    """
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    result = create_user(email, password, name)

    if result['success']:
        # Store user info in session
        session['user_id'] = result['uid']
        session['user_name'] = name
        session['user_email'] = email
        session.permanent = True
        return jsonify(result), 201
    else:
        return jsonify(result), 400


@auth_bp.route('/api/auth/login', methods=['POST'])
def api_login():
    """
    Authenticate user with email and password.
    
    Request Body:
        { "email": str, "password": str }
    
    Returns:
        200: { "success": true, "uid": str, "user": {...} }
        401: { "success": false, "error": str }
    """
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    result = login_user(email, password)

    if result['success']:
        # Store user info in session
        session['user_id'] = result['uid']
        session['user_name'] = result['user'].get('name', '')
        session['user_email'] = email
        session.permanent = True
        return jsonify(result), 200
    else:
        return jsonify(result), 401


@auth_bp.route('/api/auth/forgot-password', methods=['POST'])
def api_forgot_password():
    """
    Send password reset email.
    
    Request Body:
        { "email": str }
    
    Returns:
        200: { "success": true, "message": str }
        400: { "success": false, "error": str }
    """
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    email = data.get('email', '').strip().lower()
    result = send_password_reset(email)

    if result['success']:
        return jsonify(result), 200
    else:
        return jsonify(result), 400


@auth_bp.route('/api/auth/profile', methods=['GET'])
def api_get_profile():
    """
    Get authenticated user's profile.
    
    Returns:
        200: { "success": true, "profile": {...} }
        401: { "error": "Not authenticated" }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    profile = get_user_profile(session['user_id'])

    if profile:
        return jsonify({'success': True, 'profile': profile}), 200
    else:
        return jsonify({
            'success': True,
            'profile': {
                'uid': session['user_id'],
                'name': session.get('user_name', ''),
                'email': session.get('user_email', ''),
                'emergencyContacts': [],
                'preferences': {'theme': 'light'}
            }
        }), 200


@auth_bp.route('/api/auth/profile', methods=['PUT'])
def api_update_profile():
    """
    Update authenticated user's profile.
    
    Request Body:
        { "name": str?, "emergencyContacts": list?, "preferences": dict? }
    
    Returns:
        200: { "success": true }
        401: { "error": "Not authenticated" }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    result = update_user_profile(session['user_id'], data)

    # Update session name if changed
    if result.get('success') and 'name' in data:
        session['user_name'] = data['name']

    status_code = 200 if result['success'] else 400
    return jsonify(result), status_code


@auth_bp.route('/api/auth/check', methods=['GET'])
def api_check_auth():
    """
    Check if user is currently authenticated.
    
    Returns:
        200: { "authenticated": true, "user": {...} }
        200: { "authenticated": false }
    """
    if 'user_id' in session:
        return jsonify({
            'authenticated': True,
            'user': {
                'uid': session['user_id'],
                'name': session.get('user_name', ''),
                'email': session.get('user_email', '')
            }
        }), 200
    else:
        return jsonify({'authenticated': False}), 200
