"""
MediTrack - Adherence Tracking Service
Calculates medicine adherence percentages and generates
daily, weekly, and monthly reports for charts and statistics.
"""

from datetime import datetime, date, timedelta
from collections import defaultdict
from config import Config
from firebase_config import get_db
from services.reminder_service import demo_history


# ── Adherence Calculation ──────────────────────────────────────────
def calculate_adherence(user_id, days=7):
    """
    Calculate overall adherence percentage for the specified number of days.
    
    Formula: (taken / total_scheduled) * 100
    
    Args:
        user_id (str): User's UID
        days (int): Number of days to look back
    
    Returns:
        dict: {
            'percentage': float,
            'taken': int,
            'skipped': int,
            'total': int
        }
    """
    end = date.today()
    start = end - timedelta(days=days - 1)
    
    records = _get_records_in_range(user_id, start.isoformat(), end.isoformat())

    taken = sum(1 for r in records if r['action'] == 'taken')
    skipped = sum(1 for r in records if r['action'] == 'skipped')
    total = taken + skipped

    percentage = round((taken / total) * 100, 1) if total > 0 else 0

    return {
        'percentage': percentage,
        'taken': taken,
        'skipped': skipped,
        'total': total
    }


# ── Daily Report ───────────────────────────────────────────────────
def get_daily_report(user_id, target_date=None):
    """
    Get adherence report for a specific day.
    
    Args:
        user_id (str): User's UID
        target_date (str): Date in YYYY-MM-DD format (default: today)
    
    Returns:
        dict: {
            'date': str,
            'taken': int,
            'skipped': int,
            'total': int,
            'percentage': float,
            'medicines': list
        }
    """
    if not target_date:
        target_date = date.today().isoformat()

    records = _get_records_in_range(user_id, target_date, target_date)

    taken = sum(1 for r in records if r['action'] == 'taken')
    skipped = sum(1 for r in records if r['action'] == 'skipped')
    total = taken + skipped
    percentage = round((taken / total) * 100, 1) if total > 0 else 0

    return {
        'date': target_date,
        'taken': taken,
        'skipped': skipped,
        'total': total,
        'percentage': percentage,
        'medicines': records
    }


# ── Weekly Report ──────────────────────────────────────────────────
def get_weekly_report(user_id):
    """
    Get adherence data for the last 7 days (for weekly chart).
    
    Args:
        user_id (str): User's UID
    
    Returns:
        dict: {
            'labels': list of date strings,
            'taken': list of counts,
            'skipped': list of counts,
            'percentages': list of floats,
            'overall': float
        }
    """
    end = date.today()
    start = end - timedelta(days=6)

    records = _get_records_in_range(user_id, start.isoformat(), end.isoformat())

    # Group records by date
    daily_data = defaultdict(lambda: {'taken': 0, 'skipped': 0})
    for r in records:
        daily_data[r['date']]['taken' if r['action'] == 'taken' else 'skipped'] += 1

    labels = []
    taken_counts = []
    skipped_counts = []
    percentages = []

    current = start
    while current <= end:
        date_str = current.isoformat()
        day_label = current.strftime('%a')  # Mon, Tue, etc.

        data = daily_data.get(date_str, {'taken': 0, 'skipped': 0})
        total = data['taken'] + data['skipped']
        pct = round((data['taken'] / total) * 100, 1) if total > 0 else 0

        labels.append(day_label)
        taken_counts.append(data['taken'])
        skipped_counts.append(data['skipped'])
        percentages.append(pct)

        current += timedelta(days=1)

    total_taken = sum(taken_counts)
    total_all = total_taken + sum(skipped_counts)
    overall = round((total_taken / total_all) * 100, 1) if total_all > 0 else 0

    return {
        'labels': labels,
        'taken': taken_counts,
        'skipped': skipped_counts,
        'percentages': percentages,
        'overall': overall
    }


# ── Monthly Report ─────────────────────────────────────────────────
def get_monthly_report(user_id):
    """
    Get adherence data for the last 30 days (for monthly chart).
    
    Args:
        user_id (str): User's UID
    
    Returns:
        dict: {
            'labels': list of date strings,
            'taken': list of counts,
            'skipped': list of counts,
            'percentages': list of floats,
            'overall': float,
            'weeklyBreakdown': list of weekly summaries
        }
    """
    end = date.today()
    start = end - timedelta(days=29)

    records = _get_records_in_range(user_id, start.isoformat(), end.isoformat())

    # Group records by date
    daily_data = defaultdict(lambda: {'taken': 0, 'skipped': 0})
    for r in records:
        daily_data[r['date']]['taken' if r['action'] == 'taken' else 'skipped'] += 1

    labels = []
    taken_counts = []
    skipped_counts = []
    percentages = []

    current = start
    while current <= end:
        date_str = current.isoformat()
        day_label = current.strftime('%d %b')  # 01 Jan, etc.

        data = daily_data.get(date_str, {'taken': 0, 'skipped': 0})
        total = data['taken'] + data['skipped']
        pct = round((data['taken'] / total) * 100, 1) if total > 0 else 0

        labels.append(day_label)
        taken_counts.append(data['taken'])
        skipped_counts.append(data['skipped'])
        percentages.append(pct)

        current += timedelta(days=1)

    total_taken = sum(taken_counts)
    total_all = total_taken + sum(skipped_counts)
    overall = round((total_taken / total_all) * 100, 1) if total_all > 0 else 0

    # Weekly breakdown
    weekly_breakdown = []
    for i in range(0, 30, 7):
        week_taken = sum(taken_counts[i:i+7])
        week_skipped = sum(skipped_counts[i:i+7])
        week_total = week_taken + week_skipped
        week_pct = round((week_taken / week_total) * 100, 1) if week_total > 0 else 0
        weekly_breakdown.append({
            'week': f'Week {len(weekly_breakdown) + 1}',
            'taken': week_taken,
            'skipped': week_skipped,
            'percentage': week_pct
        })

    return {
        'labels': labels,
        'taken': taken_counts,
        'skipped': skipped_counts,
        'percentages': percentages,
        'overall': overall,
        'weeklyBreakdown': weekly_breakdown
    }


# ── Missed Medicine Statistics ─────────────────────────────────────
def get_missed_stats(user_id):
    """
    Get statistics about missed/skipped medicines.
    
    Args:
        user_id (str): User's UID
    
    Returns:
        dict: {
            'totalMissed': int,
            'mostMissed': list of {medicineName, count},
            'missedByDay': dict of {dayName: count}
        }
    """
    end = date.today()
    start = end - timedelta(days=29)

    records = _get_records_in_range(user_id, start.isoformat(), end.isoformat())
    skipped = [r for r in records if r['action'] == 'skipped']

    # Most missed medicines
    medicine_counts = defaultdict(int)
    for r in skipped:
        medicine_counts[r.get('medicineName', 'Unknown')] += 1

    most_missed = sorted(
        [{'medicineName': name, 'count': count} for name, count in medicine_counts.items()],
        key=lambda x: x['count'],
        reverse=True
    )[:5]

    # Missed by day of week
    day_counts = defaultdict(int)
    for r in skipped:
        try:
            d = datetime.fromisoformat(r['date']) if isinstance(r['date'], str) else r['date']
            day_name = d.strftime('%A')
            day_counts[day_name] += 1
        except (ValueError, KeyError):
            pass

    return {
        'totalMissed': len(skipped),
        'mostMissed': most_missed,
        'missedByDay': dict(day_counts)
    }


# ── Helper: Get Records in Date Range ──────────────────────────────
def _get_records_in_range(user_id, start_date, end_date):
    """
    Fetch history records within a date range.
    
    Args:
        user_id (str): User's UID
        start_date (str): Start date YYYY-MM-DD
        end_date (str): End date YYYY-MM-DD
    
    Returns:
        list: History records in the range
    """
    if Config.DEMO_MODE:
        return [
            r for r in demo_history.values()
            if r['userId'] == user_id
            and r['date'] >= start_date
            and r['date'] <= end_date
        ]

    try:
        db = get_db()
        docs = db.collection('history') \
            .where('userId', '==', user_id) \
            .where('date', '>=', start_date) \
            .where('date', '<=', end_date) \
            .stream()
        return [doc.to_dict() for doc in docs]
    except Exception as e:
        print(f"Error fetching records: {e}")
        return []
