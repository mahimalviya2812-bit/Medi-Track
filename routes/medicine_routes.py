"""
MediTrack - Medicine Management Routes
CRUD API endpoints for medicines and search functionality.
"""

from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for
from services.medicine_service import (
    add_medicine, get_all_medicines, get_medicine_by_id,
    get_todays_medicines, update_medicine, delete_medicine,
    search_medicine_names
)

# Create blueprint for medicine routes
medicine_bp = Blueprint('medicines', __name__)


# ── Page Routes ────────────────────────────────────────────────────

@medicine_bp.route('/medicines')
def medicines_page():
    """Serve the medicine management page."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('medicines.html')


@medicine_bp.route('/medicines/add')
def add_medicine_page():
    """Serve the add medicine form page."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('add_medicine.html')


@medicine_bp.route('/medicines/edit/<medicine_id>')
def edit_medicine_page(medicine_id):
    """Serve the edit medicine form page."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('add_medicine.html', edit_id=medicine_id)


# ── API Routes ─────────────────────────────────────────────────────

@medicine_bp.route('/api/medicines', methods=['GET'])
def api_get_medicines():
    """
    Get all medicines for the authenticated user.
    
    Returns:
        200: { "success": true, "medicines": [...] }
        401: { "error": "Not authenticated" }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    medicines = get_all_medicines(session['user_id'])
    return jsonify({'success': True, 'medicines': medicines}), 200


@medicine_bp.route('/api/medicines', methods=['POST'])
def api_add_medicine():
    """
    Add a new medicine.
    
    Request Body:
        {
            "medicineName": str,
            "dosage": str,
            "type": str (tablet|capsule|syrup|injection),
            "frequency": str (once|twice|thrice|custom),
            "reminderTimes": [str],
            "startDate": str,
            "endDate": str?,
            "notes": str?
        }
    
    Returns:
        201: { "success": true, "medicineId": str }
        400: { "success": false, "error": str }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    result = add_medicine(session['user_id'], data)
    status_code = 201 if result['success'] else 400
    return jsonify(result), status_code


@medicine_bp.route('/api/medicines/<medicine_id>', methods=['GET'])
def api_get_medicine(medicine_id):
    """
    Get a single medicine by ID.
    
    Returns:
        200: { "success": true, "medicine": {...} }
        404: { "success": false, "error": "Not found" }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    medicine = get_medicine_by_id(medicine_id, session['user_id'])
    if medicine:
        return jsonify({'success': True, 'medicine': medicine}), 200
    else:
        return jsonify({'success': False, 'error': 'Medicine not found'}), 404


@medicine_bp.route('/api/medicines/<medicine_id>', methods=['PUT'])
def api_update_medicine(medicine_id):
    """
    Update an existing medicine.
    
    Request Body: Fields to update (same as add)
    
    Returns:
        200: { "success": true }
        400/404: { "success": false, "error": str }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    result = update_medicine(medicine_id, session['user_id'], data)
    status_code = 200 if result['success'] else 400
    return jsonify(result), status_code


@medicine_bp.route('/api/medicines/<medicine_id>', methods=['DELETE'])
def api_delete_medicine(medicine_id):
    """
    Delete a medicine.
    
    Returns:
        200: { "success": true }
        404: { "success": false, "error": "Not found" }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    result = delete_medicine(medicine_id, session['user_id'])
    status_code = 200 if result['success'] else 404
    return jsonify(result), status_code


@medicine_bp.route('/api/medicines/today', methods=['GET'])
def api_get_todays_medicines():
    """
    Get all medicines scheduled for today.
    
    Returns:
        200: { "success": true, "medicines": [...] }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    medicines = get_todays_medicines(session['user_id'])
    return jsonify({'success': True, 'medicines': medicines}), 200


@medicine_bp.route('/api/medicines/search', methods=['GET'])
def api_search_medicines():
    """
    Search medicine names for autocomplete suggestions.
    
    Query Params:
        q (str): Search query (min 2 characters)
    
    Returns:
        200: { "success": true, "suggestions": [...] }
    """
    query = request.args.get('q', '').strip()
    suggestions = search_medicine_names(query)
    return jsonify({'success': True, 'suggestions': suggestions}), 200
