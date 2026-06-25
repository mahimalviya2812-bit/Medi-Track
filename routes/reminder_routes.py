"""
MediTrack - Reminder Routes
API endpoints for reminder actions (taken, skipped, snooze)
and getting today's reminder status.
"""

from flask import Blueprint, request, jsonify, session
from services.reminder_service import (
    mark_as_taken, mark_as_skipped, snooze_reminder,
    get_today_reminder_status
)

# Create blueprint for reminder routes
reminder_bp = Blueprint('reminders', __name__)


# ── API Routes ─────────────────────────────────────────────────────

@reminder_bp.route('/api/reminders/status', methods=['GET'])
def api_reminder_status():
    """
    Get today's reminder status for all medicines.
    Shows which reminders are taken, skipped, snoozed, or pending.
    
    Returns:
        200: { "success": true, "status": {medicineId_time: action} }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    status = get_today_reminder_status(session['user_id'])
    return jsonify({'success': True, 'status': status}), 200


@reminder_bp.route('/api/reminders/taken', methods=['POST'])
def api_mark_taken():
    """
    Mark a medicine reminder as taken.
    
    Request Body:
        {
            "medicineId": str,
            "medicineName": str,
            "scheduledTime": str (HH:MM)
        }
    
    Returns:
        200: { "success": true, "historyId": str }
        400: { "success": false, "error": str }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    medicine_id = data.get('medicineId')
    medicine_name = data.get('medicineName', '')
    scheduled_time = data.get('scheduledTime', '')

    if not medicine_id or not scheduled_time:
        return jsonify({'success': False, 'error': 'medicineId and scheduledTime are required'}), 400

    result = mark_as_taken(
        session['user_id'], medicine_id, medicine_name, scheduled_time
    )
    status_code = 200 if result['success'] else 400
    return jsonify(result), status_code


@reminder_bp.route('/api/reminders/skipped', methods=['POST'])
def api_mark_skipped():
    """
    Mark a medicine reminder as skipped.
    
    Request Body:
        {
            "medicineId": str,
            "medicineName": str,
            "scheduledTime": str (HH:MM)
        }
    
    Returns:
        200: { "success": true, "historyId": str }
        400: { "success": false, "error": str }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    medicine_id = data.get('medicineId')
    medicine_name = data.get('medicineName', '')
    scheduled_time = data.get('scheduledTime', '')

    if not medicine_id or not scheduled_time:
        return jsonify({'success': False, 'error': 'medicineId and scheduledTime are required'}), 400

    result = mark_as_skipped(
        session['user_id'], medicine_id, medicine_name, scheduled_time
    )
    status_code = 200 if result['success'] else 400
    return jsonify(result), status_code


@reminder_bp.route('/api/reminders/snooze', methods=['POST'])
def api_snooze():
    """
    Snooze a reminder for 10 minutes.
    
    Request Body:
        {
            "medicineId": str,
            "scheduledTime": str (HH:MM)
        }
    
    Returns:
        200: { "success": true, "snoozeUntil": str, "message": str }
        400: { "success": false, "error": str }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body is required'}), 400

    medicine_id = data.get('medicineId')
    scheduled_time = data.get('scheduledTime', '')

    if not medicine_id or not scheduled_time:
        return jsonify({'success': False, 'error': 'medicineId and scheduledTime are required'}), 400

    result = snooze_reminder(
        session['user_id'], medicine_id, scheduled_time, minutes=10
    )
    status_code = 200 if result['success'] else 400
    return jsonify(result), status_code
