"""
Saqer Bot Protection System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

import re
import time

from settings import MAX_WARNINGS

# ==========================================
# Spam Tracker
# ==========================================

user_messages = {}

# ==========================================
# Link Detection
# ==========================================

def contains_link(text):

    if not text:
        return False

    pattern = r"(https?://|www\.|t\.me/)"

    return bool(
        re.search(
            pattern,
            text.lower()
        )
    )

# ==========================================
# Forbidden Words
# ==========================================

def contains_blocked_word(
    text,
    blocked_words
):

    if not text:
        return False

    text = text.lower()

    for word in blocked_words:

        if word.lower() in text:
            return True

    return False

# ==========================================
# Spam Detection
# ==========================================

def is_spam(
    user_id,
    seconds=5,
    limit=5
):

    current_time = time.time()

    history = user_messages.get(
        user_id,
        []
    )

    history = [
        t for t in history
        if current_time - t <= seconds
    ]

    history.append(
        current_time
    )

    user_messages[user_id] = history

    return len(history) > limit

# ==========================================
# Duplicate Messages
# ==========================================

last_messages = {}

def is_duplicate(
    user_id,
    message_text
):

    if not message_text:
        return False

    key = str(user_id)

    old_text = last_messages.get(
        key
    )

    last_messages[key] = message_text

    return old_text == message_text

# ==========================================
# Warning System
# ==========================================

def should_ban(
    warning_count
):

    return warning_count >= MAX_WARNINGS

# ==========================================
# Protection Decision
# ==========================================

def analyze_message(
    text,
    blocked_words
):

    result = {
        "has_link": False,
        "has_blocked_word": False
    }

    if contains_link(text):
        result["has_link"] = True

    if contains_blocked_word(
        text,
        blocked_words
    ):
        result["has_blocked_word"] = True

    return result

