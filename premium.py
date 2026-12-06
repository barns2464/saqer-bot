"""
Saqer Bot Premium System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

from datetime import datetime, timedelta

from settings import GROUPS_FILE
from utils import load_json, save_json

# ==========================================
# Load Groups
# ==========================================

def get_groups():
    return load_json(GROUPS_FILE, {})

# ==========================================
# Save Groups
# ==========================================

def save_groups(groups):
    save_json(GROUPS_FILE, groups)

# ==========================================
# Premium Check
# ==========================================

def is_premium(group_id):

    groups = get_groups()

    group_id = str(group_id)

    if group_id not in groups:
        return False

    premium_until = groups[group_id].get(
        "premium_until"
    )

    if not premium_until:
        return False

    try:
        expire_date = datetime.fromisoformat(
            premium_until
        )

        return expire_date > datetime.now()

    except Exception:
        return False

# ==========================================
# Activate Premium
# ==========================================

def activate_premium(group_id, days=30):

    groups = get_groups()

    group_id = str(group_id)

    group_data = groups.get(group_id, {})

    expire_date = datetime.now() + timedelta(
        days=days
    )

    group_data["premium"] = True

    group_data["premium_until"] = (
        expire_date.isoformat()
    )

    groups[group_id] = group_data

    save_groups(groups)

    return True

# ==========================================
# Deactivate Premium
# ==========================================

def deactivate_premium(group_id):

    groups = get_groups()

    group_id = str(group_id)

    if group_id not in groups:
        return False

    groups[group_id]["premium"] = False

    groups[group_id]["premium_until"] = None

    save_groups(groups)

    return True

# ==========================================
# Remaining Days
# ==========================================

def get_remaining_days(group_id):

    groups = get_groups()

    group_id = str(group_id)

    if group_id not in groups:
        return 0

    premium_until = groups[group_id].get(
        "premium_until"
    )

    if not premium_until:
        return 0

    try:

        expire_date = datetime.fromisoformat(
            premium_until
        )

        remaining = (
            expire_date - datetime.now()
        ).days

        return max(
            remaining,
            0
        )

    except Exception:
        return 0

# ==========================================
# Premium Info
# ==========================================

def get_premium_info(group_id):

    return {
        "premium": is_premium(group_id),
        "days_left": get_remaining_days(
            group_id
        )
    }

