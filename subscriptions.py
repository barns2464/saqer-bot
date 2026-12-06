"""
Saqer Bot Subscription System
Developed by Abu Waad - Haitham Saleh Sarhan
"""

from aiogram.types import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton
from aiogram.enums import ChatMemberStatus

# ==========================================
# Check User Subscription
# ==========================================

async def is_subscribed(
    bot,
    user_id,
    channel_username
):

    try:

        member = await bot.get_chat_member(
            chat_id=channel_username,
            user_id=user_id
        )

        return member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR
        )

    except Exception:
        return False

# ==========================================
# Force Subscribe Keyboard
# ==========================================

def subscription_keyboard(
    channel_username
):

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📢 اشترك في القناة",
                    url=f"https://t.me/{channel_username.replace('@','')}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ تحقق من الاشتراك",
                    callback_data="check_sub"
                )
            ]
        ]
    )

# ==========================================
# Subscription Message
# ==========================================

def subscription_message():

    return (
        "📢 عذراً، يجب عليك الاشتراك في القناة أولاً.\n\n"
        "اشترك ثم اضغط على زر التحقق."
    )

# ==========================================
# Multiple Channels Check
# ==========================================

async def check_multiple_channels(
    bot,
    user_id,
    channels
):

    for channel in channels:

        ok = await is_subscribed(
            bot,
            user_id,
            channel
        )

        if not ok:
            return False

    return True

