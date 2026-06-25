"""
MediTrack - History & Adherence Routes
API endpoints for medicine history, adherence reports, and statistics.
"""

from flask import Blueprint, request, jsonify, render_template, session, redirect, url_for
from services.reminder_service import get_history
from services.adherence_service import (
    calculate_adherence, get_daily_report,
    get_weekly_report, get_monthly_report, get_missed_stats
)

# Create blueprint for history routes
history_bp = Blueprint('history', __name__)


# ── Page Routes ────────────────────────────────────────────────────

@history_bp.route('/history')
def history_page():
    """Serve the medicine history page."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('history.html')


@history_bp.route('/adherence')
def adherence_page():
    """Serve the adherence reports page."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('adherence.html')


# ── History API Routes ─────────────────────────────────────────────

@history_bp.route('/api/history', methods=['GET'])
def api_get_history():
    """
    Get medicine history with optional filters.
    
    Query Params:
        startDate (str): Filter start date (YYYY-MM-DD)
        endDate (str): Filter end date (YYYY-MM-DD)
        action (str): Filter by action (taken|skipped|all)
    
    Returns:
        200: { "success": true, "history": [...] }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    start_date = request.args.get('startDate')
    end_date = request.args.get('endDate')
    action_filter = request.args.get('action', 'all')

    records = get_history(session['user_id'], start_date, end_date, action_filter)
    return jsonify({'success': True, 'history': records}), 200


# ── Adherence API Routes ──────────────────────────────────────────

@history_bp.route('/api/adherence/overview', methods=['GET'])
def api_adherence_overview():
    """
    Get overall adherence percentage.
    
    Query Params:
        days (int): Number of days to calculate (default: 7)
    
    Returns:
        200: { "success": true, "adherence": {...} }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    days = request.args.get('days', 7, type=int)
    adherence = calculate_adherence(session['user_id'], days)
    return jsonify({'success': True, 'adherence': adherence}), 200


@history_bp.route('/api/adherence/daily', methods=['GET'])
def api_daily_report():
    """
    Get daily adherence report.
    
    Query Params:
        date (str): Target date YYYY-MM-DD (default: today)
    
    Returns:
        200: { "success": true, "report": {...} }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    target_date = request.args.get('date')
    report = get_daily_report(session['user_id'], target_date)
    return jsonify({'success': True, 'report': report}), 200


@history_bp.route('/api/adherence/weekly', methods=['GET'])
def api_weekly_report():
    """
    Get weekly adherence report with chart data.
    
    Returns:
        200: {
            "success": true,
            "report": {
                "labels": [...],
                "taken": [...],
                "skipped": [...],
                "percentages": [...],
                "overall": float
            }
        }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    report = get_weekly_report(session['user_id'])
    return jsonify({'success': True, 'report': report}), 200


@history_bp.route('/api/adherence/monthly', methods=['GET'])
def api_monthly_report():
    """
    Get monthly adherence report with chart data and weekly breakdown.
    
    Returns:
        200: {
            "success": true,
            "report": {
                "labels": [...],
                "taken": [...],
                "skipped": [...],
                "percentages": [...],
                "overall": float,
                "weeklyBreakdown": [...]
            }
        }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    report = get_monthly_report(session['user_id'])
    return jsonify({'success': True, 'report': report}), 200


@history_bp.route('/api/adherence/missed', methods=['GET'])
def api_missed_stats():
    """
    Get missed medicine statistics.
    
    Returns:
        200: {
            "success": true,
            "stats": {
                "totalMissed": int,
                "mostMissed": [...],
                "missedByDay": {...}
            }
        }
    """
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'}), 401

    stats = get_missed_stats(session['user_id'])
    return jsonify({'success': True, 'stats': stats}), 200
