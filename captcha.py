"""
Saqer Bot Captcha System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

import asyncio
import time

from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

# ==========================================
# Captcha Keyboard
# ==========================================

def captcha_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ أنا لست بوتاً",
                    callback_data="captcha_verify"
                )
            ]
        ]
    )

# ==========================================
# Captcha Message
# ==========================================

def captcha_message(
    user_name,
    timeout=300
):

    minutes = int(timeout / 60)

    return (
        f"🤖 مرحباً {user_name}\n\n"
        f"يرجى التحقق من أنك لست بوتاً.\n\n"
        f"⏳ لديك {minutes} دقيقة لإكمال التحقق."
    )

# ==========================================
# Create Captcha
# ==========================================

def create_captcha_record(
    group_store,
    group_id,
    user_id,
    timeout=300
):

    expires_at = time.time() + timeout

    return group_store.add_pending_captcha(
        group_id,
        user_id,
        expires_at
    )

# ==========================================
# Verify Captcha
# ==========================================

def verify_captcha(
    group_store,
    group_id,
    user_id
):

    record = group_store.get_pending_captcha(
        group_id,
        user_id
    )

    if not record:
        return False

    group_store.remove_pending_captcha(
        group_id,
        user_id
    )

    return True

# ==========================================
# Check Expired Captcha
# ==========================================

def is_captcha_expired(
    record
):

    if not record:
        return True

    expires_at = record.get(
        "expires_at",
        0
    )

    return time.time() > expires_at

# ==========================================
# Cleanup Task
# ==========================================

async def captcha_cleanup_loop(
    bot,
    group_store,
    interval=30
):

    while True:

        try:

            records = (
                group_store
                .list_pending_captchas()
            )

            current_time = time.time()

            for (
                group_id,
                user_id,
                expires_at,
                message_id
            ) in records:

                if current_time < expires_at:
                    continue

                try:

                    await bot.ban_chat_member(
                        group_id,
                        user_id
                    )

                    await bot.unban_chat_member(
                        group_id,
                        user_id
                    )

                except Exception:
                    pass

                try:

                    if message_id:

                        await bot.delete_message(
                            group_id,
                            message_id
                        )

                except Exception:
                    pass

                group_store.remove_pending_captcha(
                    group_id,
                    user_id
                )

        except Exception:
            pass

        await asyncio.sleep(interval)

