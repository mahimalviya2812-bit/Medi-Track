"""
MediTrack - Extra Features Routes
API endpoints for water intake tracker, emergency contacts, and health tips.
"""

import random
from datetime import date
from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for
from config import Config
from firebase_config import get_db


# Create blueprint for extras routes
extras_bp = Blueprint('extras', __name__)

# ── Demo Mode Storage ──────────────────────────────────────────────
demo_water = {}  # {date_uid: {glasses, goal}}


# ── Page Route ─────────────────────────────────────────────────────

@extras_bp.route('/extras')
def extras_page():
    """Serve the extras page (water tracker, emergency contacts, health tips)."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('extras.html')


# ── Water Intake API ───────────────────────────────────────────────

@extras_bp.route('/api/water', methods=['GET'])
def api_get_water():
    """
    Get today's water intake data.
    
    Returns:
        200: { "success": true, "water": { "glasses": int, "goal": int } }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    today = date.today().isoformat()
    uid = session['user_id']
    key = f"{today}_{uid}"

    if Config.DEMO_MODE:
        data = demo_water.get(key, {'glasses': 0, 'goal': 8})
        return jsonify({'success': True, 'water': data}), 200

    try:
        db = get_db()
        doc = db.collection('waterIntake').document(key).get()
        if doc.exists:
            return jsonify({'success': True, 'water': doc.to_dict()}), 200
        return jsonify({'success': True, 'water': {'glasses': 0, 'goal': 8}}), 200
    except Exception as e:
        return jsonify({'success': True, 'water': {'glasses': 0, 'goal': 8}}), 200


@extras_bp.route('/api/water', methods=['POST'])
def api_update_water():
    """
    Update water intake (add or set glasses count).
    
    Request Body:
        { "glasses": int }  — sets the count
        OR
        { "action": "add" }  — increments by 1
        { "action": "remove" }  — decrements by 1
    
    Returns:
        200: { "success": true, "water": { "glasses": int, "goal": int } }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    today = date.today().isoformat()
    uid = session['user_id']
    key = f"{today}_{uid}"

    # Get current data
    if Config.DEMO_MODE:
        current = demo_water.get(key, {'glasses': 0, 'goal': 8})
    else:
        try:
            db = get_db()
            doc = db.collection('waterIntake').document(key).get()
            current = doc.to_dict() if doc.exists else {'glasses': 0, 'goal': 8}
        except Exception:
            current = {'glasses': 0, 'goal': 8}

    # Update based on action
    action = data.get('action')
    if action == 'add':
        current['glasses'] = min(current['glasses'] + 1, 20)
    elif action == 'remove':
        current['glasses'] = max(current['glasses'] - 1, 0)
    elif 'glasses' in data:
        current['glasses'] = max(0, min(int(data['glasses']), 20))

    if 'goal' in data:
        current['goal'] = max(1, min(int(data['goal']), 20))

    # Save
    current['userId'] = uid
    current['date'] = today

    if Config.DEMO_MODE:
        demo_water[key] = current
    else:
        try:
            db = get_db()
            db.collection('waterIntake').document(key).set(current)
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500

    return jsonify({'success': True, 'water': current}), 200


# ── Emergency Contacts API ─────────────────────────────────────────

@extras_bp.route('/api/emergency-contacts', methods=['GET'])
def api_get_contacts():
    """
    Get user's emergency contacts.
    
    Returns:
        200: { "success": true, "contacts": [...] }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    from services.auth_service import get_user_profile
    profile = get_user_profile(session['user_id'])

    contacts = profile.get('emergencyContacts', []) if profile else []
    return jsonify({'success': True, 'contacts': contacts}), 200


@extras_bp.route('/api/emergency-contacts', methods=['POST'])
def api_save_contacts():
    """
    Save emergency contacts list.
    
    Request Body:
        { "contacts": [{ "name": str, "phone": str, "relation": str }] }
    
    Returns:
        200: { "success": true }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    contacts = data.get('contacts', [])

    from services.auth_service import update_user_profile
    result = update_user_profile(session['user_id'], {'emergencyContacts': contacts})

    status_code = 200 if result['success'] else 400
    return jsonify(result), status_code


# ── Health Tips API ────────────────────────────────────────────────

@extras_bp.route('/api/health-tips', methods=['GET'])
def api_health_tips():
    """
    Get daily health tips (rotated based on date + random selection).
    
    Returns:
        200: { "success": true, "tips": [str, str, str] }
    """
    # Use today's date as seed for consistent daily tips
    today = date.today()
    seed = today.toordinal()
    rng = random.Random(seed)

    # Select 3 random tips for the day
    tips = rng.sample(Config.HEALTH_TIPS, min(3, len(Config.HEALTH_TIPS)))

    return jsonify({'success': True, 'tips': tips}), 200
