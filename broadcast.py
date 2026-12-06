"""
Saqer Bot Broadcast System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

import asyncio

from utils import load_json
from logs import add_log
from settings import USERS_FILE

# ==========================================
# Load Users
# ==========================================

def get_users():

    return load_json(
        USERS_FILE,
        {}
    )

# ==========================================
# Broadcast Message
# ==========================================

async def broadcast_message(
    message
):

    users = get_users()

    success = 0
    failed = 0

    for user_id in users.keys():

        try:

            await message.copy_to(
                int(user_id)
            )

            success += 1

            await asyncio.sleep(
                0.05
            )

        except Exception:

            failed += 1

    add_log(
        f"Broadcast Sent | Success={success} | Failed={failed}"
    )

    return {
        "success": success,
        "failed": failed,
        "total": success + failed
    }

# ==========================================
# Broadcast Text
# ==========================================

async def broadcast_text(
    bot,
    text
):

    users = get_users()

    success = 0
    failed = 0

    for user_id in users.keys():

        try:

            await bot.send_message(
                int(user_id),
                text
            )

            success += 1

            await asyncio.sleep(
                0.05
            )

        except Exception:

            failed += 1

    add_log(
        f"Text Broadcast | Success={success} | Failed={failed}"
    )

    return {
        "success": success,
        "failed": failed
    }

# ==========================================
# Broadcast Statistics
# ==========================================

def format_broadcast_result(
    result
):

    return (
        "📢 تم الانتهاء من البث\n\n"
        f"✅ نجح: {result['success']}\n"
        f"❌ فشل: {result['failed']}\n"
        f"📨 الإجمالي: {result['total']}"
    )

# ==========================================
# User Count
# ==========================================

def total_targets():

    return len(
        get_users()
    )

