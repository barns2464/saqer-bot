"""
Saqer Bot Settings
Developed by Abu Waad - Haitham Saleh Sarhan
"""

# ==========================================
# Bot Configuration
# ==========================================

BOT_TOKEN = "9190770618:AAG9KxQsmbM2u9iROxStqdpQ8hlhHBg-0EY"

ADMIN_ID = 799886198

# ==========================================
# Bot Information
# ==========================================

BOT_NAME = "Saqer Bot"

BOT_VERSION = "1.0.0"

BOT_DESCRIPTION = "بوت صقر الاحترافي لإدارة مجموعات تيليجرام"

# ==========================================
# Developer Information
# ==========================================

DEVELOPER_NAME = "أبو وعد هيثم صالح سرحان"

DEVELOPER_TELEGRAM = "@H.Saleh5"

DEVELOPER_PHONE = "+967777680353"

DEVELOPER_CHANNEL = "https://t.me/abuwaadStore"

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
# Forced Subscription
# ==========================================

REQUIRED_CHANNELS = [
    "@abuwaadStore"
]

# ==========================================
# Backup Settings
# ==========================================

BACKUP_FOLDER = "backups"

# ==========================================
# Data Files
# ==========================================

USERS_FILE = "users.json"

GROUPS_FILE = "groups.json"

ADMINS_FILE = "admins.json"

BANNED_FILE = "banned.json"

LOGS_FILE = "logs.json"

SETTINGS_FILE = "settings.json"

# ==========================================
# Default Messages
# ==========================================

DEFAULT_WELCOME_MESSAGE = (
    "🦅 أهلاً وسهلاً بك في المجموعة.\n\n"
    "يرجى قراءة القوانين والالتزام بها."
)

BANNED_MESSAGE = (
    "🚫 تم حظر حسابك من استخدام البوت."
)

FORCE_SUB_MESSAGE = (
    "📢 يجب عليك الاشتراك في القناة أولاً ثم إعادة المحاولة."
)

# ==========================================
# Protection Settings
# ==========================================

ANTI_SPAM_ENABLED = True

LINK_PROTECTION_ENABLED = True

AUTO_DELETE_LINKS = True

# ==========================================
# Analytics Settings
# ==========================================

ENABLE_STATISTICS = True

ENABLE_LOGGING = True

# ==========================================
# Flask Settings
# ==========================================

FLASK_HOST = "0.0.0.0"

FLASK_PORT = 8080
