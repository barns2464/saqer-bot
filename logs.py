"""
Saqer Bot Logging System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

from settings import LOGS_FILE
from utils import load_json, save_json, get_datetime

# ==========================================
# Add Log
# ==========================================

def add_log(action, user_id=None, group_id=None):
    logs = load_json(LOGS_FILE, [])

    logs.append(
        {
            "time": get_datetime(),
            "action": action,
            "user_id": user_id,
            "group_id": group_id
        }
    )

    # الاحتفاظ بآخر 1000 عملية فقط
    logs = logs[-1000:]

    save_json(LOGS_FILE, logs)

# ==========================================
# Get Logs
# ==========================================

def get_logs(limit=50):

    logs = load_json(LOGS_FILE, [])

    return list(reversed(logs[-limit:]))

# ==========================================
# Clear Logs
# ==========================================

def clear_logs():

    save_json(LOGS_FILE, [])

# ==========================================
# Statistics
# ==========================================

def total_logs():

    logs = load_json(LOGS_FILE, [])

    return len(logs)

