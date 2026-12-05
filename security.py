
"""
Saqer Bot Security System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

from settings import ADMIN_ID, ADMINS_FILE, BANNED_FILE
from utils import load_json, save_json

# ==========================================
# Owner Check
# ==========================================

def is_owner(user_id):
    return int(user_id) == int(ADMIN_ID)

# ==========================================
# Admin Management
# ==========================================

def get_admins():
    return load_json(ADMINS_FILE, {})

def is_admin(user_id):
    admins = get_admins()

    if is_owner(user_id):
        return True

    return str(user_id) in admins

def add_admin(user_id, rank="admin"):

    admins = get_admins()

    admins[str(user_id)] = {
        "rank": rank
    }

    save_json(ADMINS_FILE, admins)

    return True

def remove_admin(user_id):

    admins = get_admins()

    admins.pop(str(user_id), None)

    save_json(ADMINS_FILE, admins)

    return True

# ==========================================
# Ban Management
# ==========================================

def get_banned():
    return load_json(BANNED_FILE, {})

def is_banned(user_id):

    banned = get_banned()

    return str(user_id) in banned

def ban_user(user_id, reason="No reason"):

    banned = get_banned()

    banned[str(user_id)] = {
        "reason": reason
    }

    save_json(BANNED_FILE, banned)

    return True

def unban_user(user_id):

    banned = get_banned()

    banned.pop(str(user_id), None)

    save_json(BANNED_FILE, banned)

    return True

# ==========================================
# Permission Check
# ==========================================

def can_use_owner_panel(user_id):

    return is_owner(user_id)

def can_use_admin_panel(user_id):

    return is_admin(user_id)

# ==========================================
# Roles
# ==========================================

def get_admin_rank(user_id):

    admins = get_admins()

    if is_owner(user_id):
        return "owner"

    if str(user_id) in admins:
        return admins[str(user_id)].get(
            "rank",
            "admin"
        )

    return "user"
