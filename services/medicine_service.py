"""
MediTrack - Medicine Management Service
Handles CRUD operations for medicines in Firestore or demo storage.
Includes validation, filtering, and search functionality.
"""

import uuid
from datetime import datetime, date
from config import Config
from firebase_config import get_db


# ── Demo Mode Storage ──────────────────────────────────────────────
demo_medicines = {}

# ── Common Medicine Names for Search Suggestions ───────────────────
COMMON_MEDICINES = [
    "Paracetamol", "Ibuprofen", "Amoxicillin", "Azithromycin",
    "Metformin", "Amlodipine", "Atorvastatin", "Omeprazole",
    "Losartan", "Cetirizine", "Pantoprazole", "Montelukast",
    "Dolo 650", "Crocin", "Combiflam", "Allegra",
    "Aspirin", "Ciprofloxacin", "Doxycycline", "Metoprolol",
    "Diclofenac", "Ranitidine", "Levothyroxine", "Lisinopril",
    "Gabapentin", "Prednisone", "Insulin", "Salbutamol",
    "Vitamin D3", "Vitamin B12", "Vitamin C", "Iron Supplement",
    "Calcium Supplement", "Multivitamin", "Omega-3", "Folic Acid",
    "Cough Syrup", "ORS Powder", "Antacid Gel", "Eye Drops"
]


# ── Validation ─────────────────────────────────────────────────────
VALID_TYPES = ['tablet', 'capsule', 'syrup', 'injection']
VALID_FREQUENCIES = ['once', 'twice', 'thrice', 'custom']


def validate_medicine_data(data):
    """
    Validate medicine input data.
    
    Args:
        data (dict): Medicine data to validate
    
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    required_fields = ['medicineName', 'dosage', 'type', 'frequency', 'startDate']

    for field in required_fields:
        if not data.get(field):
            return False, f'{field} is required'

    if data['type'].lower() not in VALID_TYPES:
        return False, f'Invalid medicine type. Must be one of: {", ".join(VALID_TYPES)}'

    if data['frequency'].lower() not in VALID_FREQUENCIES:
        return False, f'Invalid frequency. Must be one of: {", ".join(VALID_FREQUENCIES)}'

    # Validate reminder times
    reminder_times = data.get('reminderTimes', [])
    if not reminder_times:
        return False, 'At least one reminder time is required'

    return True, None


# ── Create Medicine ────────────────────────────────────────────────
def add_medicine(user_id, data):
    """
    Add a new medicine for a user.
    
    Args:
        user_id (str): Owner user's UID
        data (dict): Medicine data
    
    Returns:
        dict: {'success': True, 'medicineId': str} or {'success': False, 'error': str}
    """
    # Validate input
    is_valid, error = validate_medicine_data(data)
    if not is_valid:
        return {'success': False, 'error': error}

    medicine_id = str(uuid.uuid4())[:12]
    
    medicine = {
        'medicineId': medicine_id,
        'userId': user_id,
        'medicineName': data['medicineName'].strip(),
        'dosage': data['dosage'].strip(),
        'type': data['type'].lower(),
        'frequency': data['frequency'].lower(),
        'reminderTimes': data.get('reminderTimes', ['08:00']),
        'startDate': data['startDate'],
        'endDate': data.get('endDate', ''),
        'status': 'active',
        'notes': data.get('notes', ''),
        'createdAt': datetime.now().isoformat()
    }

    if Config.DEMO_MODE:
        demo_medicines[medicine_id] = medicine
        return {'success': True, 'medicineId': medicine_id, 'medicine': medicine}

    try:
        db = get_db()
        db.collection('medicines').document(medicine_id).set(medicine)
        return {'success': True, 'medicineId': medicine_id, 'medicine': medicine}
    except Exception as e:
        return {'success': False, 'error': f'Failed to add medicine: {str(e)}'}


# ── Read Medicines ─────────────────────────────────────────────────
def get_all_medicines(user_id):
    """
    Get all medicines for a user.
    
    Args:
        user_id (str): User's UID
    
    Returns:
        list: List of medicine dictionaries
    """
    if Config.DEMO_MODE:
        return [
            med for med in demo_medicines.values()
            if med['userId'] == user_id
        ]

    try:
        db = get_db()
        docs = db.collection('medicines') \
            .where('userId', '==', user_id) \
            .stream()
        return [doc.to_dict() for doc in docs]
    except Exception as e:
        print(f"Error fetching medicines: {e}")
        return []


def get_medicine_by_id(medicine_id, user_id):
    """
    Get a single medicine by ID (with ownership verification).
    
    Args:
        medicine_id (str): Medicine document ID
        user_id (str): User's UID (for ownership check)
    
    Returns:
        dict or None: Medicine data if found and owned by user
    """
    if Config.DEMO_MODE:
        med = demo_medicines.get(medicine_id)
        if med and med['userId'] == user_id:
            return med
        return None

    try:
        db = get_db()
        doc = db.collection('medicines').document(medicine_id).get()
        if doc.exists:
            data = doc.to_dict()
            if data['userId'] == user_id:
                return data
        return None
    except Exception as e:
        print(f"Error fetching medicine: {e}")
        return None


def get_todays_medicines(user_id):
    """
    Get medicines that are active and scheduled for today.
    
    Args:
        user_id (str): User's UID
    
    Returns:
        list: List of today's active medicines with reminder times
    """
    today = date.today().isoformat()
    all_meds = get_all_medicines(user_id)

    todays_meds = []
    for med in all_meds:
        if med['status'] != 'active':
            continue

        # Check if today falls within the medicine's date range
        start = med.get('startDate', '')
        end = med.get('endDate', '')

        if start and today < start:
            continue
        if end and today > end:
            continue

        todays_meds.append(med)

    return todays_meds


# ── Update Medicine ────────────────────────────────────────────────
def update_medicine(medicine_id, user_id, data):
    """
    Update an existing medicine.
    
    Args:
        medicine_id (str): Medicine to update
        user_id (str): User's UID (ownership check)
        data (dict): Fields to update
    
    Returns:
        dict: {'success': True} or {'success': False, 'error': str}
    """
    # Verify ownership
    existing = get_medicine_by_id(medicine_id, user_id)
    if not existing:
        return {'success': False, 'error': 'Medicine not found'}

    # Only allow specific fields to be updated
    allowed_fields = {
        'medicineName', 'dosage', 'type', 'frequency',
        'reminderTimes', 'startDate', 'endDate', 'status', 'notes'
    }
    filtered = {k: v for k, v in data.items() if k in allowed_fields}
    filtered['updatedAt'] = datetime.now().isoformat()

    if Config.DEMO_MODE:
        demo_medicines[medicine_id].update(filtered)
        return {'success': True, 'medicine': demo_medicines[medicine_id]}

    try:
        db = get_db()
        db.collection('medicines').document(medicine_id).update(filtered)
        return {'success': True}
    except Exception as e:
        return {'success': False, 'error': f'Update failed: {str(e)}'}


# ── Delete Medicine ────────────────────────────────────────────────
def delete_medicine(medicine_id, user_id):
    """
    Delete a medicine (with ownership verification).
    
    Args:
        medicine_id (str): Medicine to delete
        user_id (str): User's UID (ownership check)
    
    Returns:
        dict: {'success': True} or {'success': False, 'error': str}
    """
    existing = get_medicine_by_id(medicine_id, user_id)
    if not existing:
        return {'success': False, 'error': 'Medicine not found'}

    if Config.DEMO_MODE:
        del demo_medicines[medicine_id]
        return {'success': True}

    try:
        db = get_db()
        db.collection('medicines').document(medicine_id).delete()
        return {'success': True}
    except Exception as e:
        return {'success': False, 'error': f'Delete failed: {str(e)}'}


# ── Search Medicines ───────────────────────────────────────────────
def search_medicine_names(query):
    """
    Search common medicine names for autocomplete suggestions.
    
    Args:
        query (str): Search query (prefix match)
    
    Returns:
        list: Matching medicine names (max 10)
    """
    if not query or len(query) < 2:
        return []

    query_lower = query.lower()
    matches = [
        name for name in COMMON_MEDICINES
        if query_lower in name.lower()
    ]
    return matches[:10]
