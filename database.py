"""
Saqer Bot Database Manager
Developed by Abu Waad - Haitham Saleh Sarhan
"""

from utils import ensure_file
from settings import (
    USERS_FILE,
    GROUPS_FILE,
    ADMINS_FILE,
    BANNED_FILE,
    LOGS_FILE,
    SETTINGS_FILE
)

# ==========================================
# Create Required Files
# ==========================================

def initialize_database():

    ensure_file(USERS_FILE, {})
    ensure_file(GROUPS_FILE, {})
    ensure_file(ADMINS_FILE, {})
    ensure_file(BANNED_FILE, {})
    ensure_file(LOGS_FILE, [])
    ensure_file(SETTINGS_FILE, {
        "maintenance": False,
        "forced_subscription": False,
        "broadcast_enabled": True
    })

# ==========================================
# Database Status
# ==========================================

def database_status():

    return {
        "users": USERS_FILE,
        "groups": GROUPS_FILE,
        "admins": ADMINS_FILE,
        "banned": BANNED_FILE,
        "logs": LOGS_FILE,
        "settings": SETTINGS_FILE
    }

