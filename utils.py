"""
Saqer Bot Utilities
Developed by Abu Waad - Haitham Saleh Sarhan
"""

import json
import os
from datetime import datetime

# ==========================================
# JSON Functions
# ==========================================

def load_json(file_name, default=None):
    try:
        with open(file_name, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default if default is not None else {}

def save_json(file_name, data):
    with open(file_name, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=4
        )

# ==========================================
# File Functions
# ==========================================

def ensure_file(file_name, default=None):
    if not os.path.exists(file_name):
        save_json(
            file_name,
            default if default is not None else {}
        )

# ==========================================
# Time Functions
# ==========================================

def get_datetime():
    return datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

# ==========================================
# User Functions
# ==========================================

def format_user(user):
    full_name = user.full_name

    username = (
        f"@{user.username}"
        if user.username
        else "لا يوجد"
    )

    return (
        f"👤 الاسم: {full_name}\n"
        f"🔗 المعرف: {username}\n"
        f"🆔 ID: {user.id}"
    )

# ==========================================
# Number Formatting
# ==========================================

def format_number(number):
    return f"{number:,}"

# ==========================================
# Text Functions
# ==========================================

def truncate_text(text, length=100):
    if len(text) <= length:
        return text

    return text[:length] + "..."
