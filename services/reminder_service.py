"""
MediTrack - Reminder Service
Handles reminder scheduling, taken/skipped/snooze actions,
and stores medicine intake history records.
"""

import uuid
from datetime import datetime, date, timedelta
from config import Config
from firebase_config import get_db


# ── Demo Mode Storage ──────────────────────────────────────────────
demo_history = {}
demo_snoozes = {}  # {medicine_id_time: snooze_until_timestamp}


# ── Record Actions ─────────────────────────────────────────────────
def mark_as_taken(user_id, medicine_id, medicine_name, scheduled_time):
    """
    Record that a medicine was taken.
    
    Args:
        user_id (str): User's UID
        medicine_id (str): Medicine document ID
        medicine_name (str): Medicine name for display
        scheduled_time (str): Originally scheduled time (HH:MM)
    
    Returns:
        dict: {'success': True, 'historyId': str}
    """
    return _record_action(user_id, medicine_id, medicine_name, scheduled_time, 'taken')


def mark_as_skipped(user_id, medicine_id, medicine_name, scheduled_time):
    """
    Record that a medicine was skipped.
    
    Args:
        user_id (str): User's UID
        medicine_id (str): Medicine document ID
        medicine_name (str): Medicine name for display
        scheduled_time (str): Originally scheduled time (HH:MM)
    
    Returns:
        dict: {'success': True, 'historyId': str}
    """
    return _record_action(user_id, medicine_id, medicine_name, scheduled_time, 'skipped')


def snooze_reminder(user_id, medicine_id, scheduled_time, minutes=10):
    """
    Snooze a reminder for specified minutes.
    
    Args:
        user_id (str): User's UID
        medicine_id (str): Medicine document ID
        scheduled_time (str): Original reminder time
        minutes (int): Minutes to snooze (default 10)
    
    Returns:
        dict: {'success': True, 'snoozeUntil': str}
    """
    snooze_until = datetime.now() + timedelta(minutes=minutes)
    snooze_key = f"{medicine_id}_{scheduled_time}_{date.today().isoformat()}"

    if Config.DEMO_MODE:
        demo_snoozes[snooze_key] = {
            'userId': user_id,
            'medicineId': medicine_id,
            'originalTime': scheduled_time,
            'snoozeUntil': snooze_until.isoformat(),
            'date': date.today().isoformat()
        }
    else:
        try:
            db = get_db()
            db.collection('snoozes').document(snooze_key).set({
                'userId': user_id,
                'medicineId': medicine_id,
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


def _record_action(user_id, medicine_id, medicine_name, scheduled_time, action):
    """
    Internal method to record a medicine action (taken/skipped) in history.
    
    Args:
        user_id (str): User's UID
        medicine_id (str): Medicine ID
        medicine_name (str): Medicine name
        scheduled_time (str): Scheduled time
        action (str): 'taken' or 'skipped'
    
    Returns:
        dict: {'success': True, 'historyId': str}
    """
    history_id = str(uuid.uuid4())[:12]
    today = date.today().isoformat()
    now = datetime.now()

    record = {
        'historyId': history_id,
        'userId': user_id,
        'medicineId': medicine_id,
        'medicineName': medicine_name,
        'scheduledTime': scheduled_time,
        'actionTime': now.isoformat(),
        'action': action,
        'date': today,
        'timestamp': now.timestamp()
    }

    if Config.DEMO_MODE:
        demo_history[history_id] = record
        return {'success': True, 'historyId': history_id}

    try:
        db = get_db()
        db.collection('history').document(history_id).set(record)
        return {'success': True, 'historyId': history_id}
    except Exception as e:
        return {'success': False, 'error': f'Failed to record: {str(e)}'}


# ── Get Today's Reminders Status ───────────────────────────────────
def get_today_reminder_status(user_id):
    """
    Get status of all reminders for today (which are taken, skipped, pending).
    
    Args:
        user_id (str): User's UID
    
    Returns:
        dict: {medicine_id_time: 'taken'/'skipped'/'snoozed'/'pending'}
    """
    today = date.today().isoformat()
    status_map = {}

    if Config.DEMO_MODE:
        for record in demo_history.values():
            if record['userId'] == user_id and record['date'] == today:
                key = f"{record['medicineId']}_{record['scheduledTime']}"
                status_map[key] = record['action']

        # Check snoozes
        for key, snooze in demo_snoozes.items():
            if snooze['userId'] == user_id and snooze['date'] == today:
                med_key = f"{snooze['medicineId']}_{snooze['originalTime']}"
                if med_key not in status_map:
                    if datetime.fromisoformat(snooze['snoozeUntil']) > datetime.now():
                        status_map[med_key] = 'snoozed'
    else:
        try:
            db = get_db()
            # Get today's history records
            docs = db.collection('history') \
                .where('userId', '==', user_id) \
                .where('date', '==', today) \
                .stream()
            
            for doc in docs:
                data = doc.to_dict()
                key = f"{data['medicineId']}_{data['scheduledTime']}"
                status_map[key] = data['action']

            # Check snoozes
            snooze_docs = db.collection('snoozes') \
                .where('userId', '==', user_id) \
                .where('date', '==', today) \
                .stream()

            for doc in snooze_docs:
                data = doc.to_dict()
                med_key = f"{data['medicineId']}_{data['originalTime']}"
                if med_key not in status_map:
                    if datetime.fromisoformat(data['snoozeUntil']) > datetime.now():
                        status_map[med_key] = 'snoozed'

        except Exception as e:
            print(f"Error getting reminder status: {e}")

    return status_map


# ── Get History Records ────────────────────────────────────────────
def get_history(user_id, start_date=None, end_date=None, action_filter=None):
    """
    Get medicine history records with optional filters.
    
    Args:
        user_id (str): User's UID
        start_date (str): Filter start date (YYYY-MM-DD)
        end_date (str): Filter end date (YYYY-MM-DD)
        action_filter (str): Filter by action type ('taken', 'skipped', or None for all)
    
    Returns:
        list: List of history records sorted by timestamp (newest first)
    """
    if Config.DEMO_MODE:
        records = [
            r for r in demo_history.values()
            if r['userId'] == user_id
        ]

        if start_date:
            records = [r for r in records if r['date'] >= start_date]
        if end_date:
            records = [r for r in records if r['date'] <= end_date]
        if action_filter and action_filter != 'all':
            records = [r for r in records if r['action'] == action_filter]

        # Sort by timestamp descending (newest first)
        records.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
        return records

    try:
        db = get_db()
        query = db.collection('history').where('userId', '==', user_id)

        if start_date:
            query = query.where('date', '>=', start_date)
        if end_date:
            query = query.where('date', '<=', end_date)
        if action_filter and action_filter != 'all':
            query = query.where('action', '==', action_filter)

        docs = query.order_by('timestamp', direction='DESCENDING').stream()
        return [doc.to_dict() for doc in docs]

    except Exception as e:
        print(f"Error fetching history: {e}")
        return []
