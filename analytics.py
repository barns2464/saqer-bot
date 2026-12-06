"""
Saqer Bot Analytics System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

from utils import load_json
from settings import (
    USERS_FILE,
    GROUPS_FILE,
    ADMINS_FILE,
    BANNED_FILE,
    LOGS_FILE
)

# ==========================================
# Basic Statistics
# ==========================================

def total_users():

    users = load_json(
        USERS_FILE,
        {}
    )

    return len(users)

# ==========================================
# Total Groups
# ==========================================

def total_groups():

    groups = load_json(
        GROUPS_FILE,
        {}
    )

    return len(groups)

# ==========================================
# Total Admins
# ==========================================

def total_admins():

    admins = load_json(
        ADMINS_FILE,
        {}
    )

    return len(admins)

# ==========================================
# Total Banned Users
# ==========================================

def total_banned():

    banned = load_json(
        BANNED_FILE,
        {}
    )

    return len(banned)

# ==========================================
# Total Logs
# ==========================================

def total_logs():

    logs = load_json(
        LOGS_FILE,
        []
    )

    return len(logs)

# ==========================================
# Premium Groups
# ==========================================

def total_premium_groups():

    groups = load_json(
        GROUPS_FILE,
        {}
    )

    count = 0

    for group_data in groups.values():

        if group_data.get("premium"):
            count += 1

    return count

# ==========================================
# Full Statistics
# ==========================================

def get_full_stats():

    return {
        "users": total_users(),
        "groups": total_groups(),
        "admins": total_admins(),
        "banned": total_banned(),
        "premium": total_premium_groups(),
        "logs": total_logs()
    }

# ==========================================
# Developer Dashboard
# ==========================================

def stats_text():

    stats = get_full_stats()

    return (
        "📊 إحصائيات البوت\n\n"

        f"👤 المستخدمون: {stats['users']}\n"
        f"👥 المجموعات: {stats['groups']}\n"
        f"🛡 المشرفون: {stats['admins']}\n"
        f"🚫 المحظورون: {stats['banned']}\n"
        f"💎 المجموعات المميزة: {stats['premium']}\n"
        f"📝 السجلات: {stats['logs']}\n"
    )

