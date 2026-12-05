
"""
Saqer Bot Settings
Developed by Abu Waad - Haitham Saleh Sarhan
"""

import os

# ==========================================
# Bot Configuration
# ==========================================

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "799886198"))

# ==========================================
# Developer Information
# ==========================================

DEVELOPER_NAME = "أبو وعد هيثم صالح سرحان"

DEVELOPER_USERNAME = "@H.Saleh5"

DEVELOPER_PHONE = "+967777680353"

DEVELOPER_CHANNEL = "https://t.me/abuwaadStore"

# ==========================================
# Bot Information
# ==========================================

BOT_NAME = "Saqer Bot"

BOT_VERSION = "1.0.0"

BOT_DESCRIPTION = "بوت احترافي لإدارة مجموعات تيليجرام"

# ==========================================
# Security Settings
# ==========================================

MAX_WARNINGS = 3

DEFAULT_MUTE_HOURS = 24

CAPTCHA_TIMEOUT = 300

# ==========================================
# Premium Settings
# ==========================================

PREMIUM_ENABLED = True

PREMIUM_MAX_GROUPS = 50

# ==========================================
# Backup Settings
# ==========================================

BACKUP_FOLDER = "backups"

# ==========================================
# Files
# ==========================================

USERS_FILE = "users.json"

GROUPS_FILE = "groups.json"

ADMINS_FILE = "admins.json"

BANNED_FILE = "banned.json"

LOGS_FILE = "logs.json"

SETTINGS_FILE = "settings.json"
