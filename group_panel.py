"""
Saqer Bot Group Control Panel
Developed by Abu Waad - Haitham Saleh Sarhan
"""

from aiogram import Router, F
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

router = Router()

# ==========================================
# Main Keyboard
# ==========================================

def admin_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🦅 إدارة مجموعاتي",
                    callback_data="list_groups"
                )
            ],
            [
                InlineKeyboardButton(
                    text="👋 الترحيب",
                    callback_data="welcome_menu"
                ),
                InlineKeyboardButton(
                    text="🛡 الحماية",
                    callback_data="protection_menu"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🤖 الردود",
                    callback_data="replies_menu"
                ),
                InlineKeyboardButton(
                    text="🚫 الكلمات",
                    callback_data="blocked_menu"
                )
            ],
            [
                InlineKeyboardButton(
                    text="📊 الإحصائيات",
                    callback_data="stats_menu"
                ),
                InlineKeyboardButton(
                    text="📋 القوانين",
                    callback_data="rules_menu"
                )
            ],
            [
                InlineKeyboardButton(
                    text="💎 البريميوم",
                    callback_data="premium_menu"
                ),
                InlineKeyboardButton(
                    text="⚙️ الإعدادات",
                    callback_data="settings_menu"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🎧 الدعم الفني",
                    url="https://t.me/yemen96"
                )
            ]
        ]
    )

# ==========================================
# Main Panel
# ==========================================

@router.callback_query(F.data == "admin_main")
async def admin_main(c: CallbackQuery):

    await c.message.edit_text(
        "🦅 لوحة إدارة المجموعة\n\nاختر القسم المطلوب:",
        reply_markup=admin_keyboard()
    )

# ==========================================
# Groups List
# ==========================================

@router.callback_query(F.data == "list_groups")
async def list_groups(c: CallbackQuery):

    await c.message.edit_text(
        "👥 قائمة المجموعات\n\nسيتم عرض المجموعات المسجلة هنا قريبًا.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Welcome System
# ==========================================

@router.callback_query(F.data == "welcome_menu")
async def welcome_menu(c: CallbackQuery):

    await c.message.edit_text(
        "👋 إدارة الترحيب\n\n"
        "يمكنك من هنا إدارة رسالة الترحيب وصورة الترحيب.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="✅ تفعيل الترحيب",
                        callback_data="welcome_enable"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="✏️ تعديل الرسالة",
                        callback_data="welcome_edit"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Protection System
# ==========================================

@router.callback_query(F.data == "protection_menu")
async def protection_menu(c: CallbackQuery):

    await c.message.edit_text(
        "🛡 نظام الحماية\n\n"
        "إدارة الروابط والسبام والإعلانات.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔗 الروابط",
                        callback_data="links_settings"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🚫 السبام",
                        callback_data="spam_settings"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Replies
# ==========================================

@router.callback_query(F.data == "replies_menu")
async def replies_menu(c: CallbackQuery):

    await c.message.edit_text(
        "🤖 الردود التلقائية\n\n"
        "إضافة وإدارة الردود التلقائية.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="➕ إضافة رد",
                        callback_data="reply_add"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="📋 عرض الردود",
                        callback_data="reply_list"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Blocked Words
# ==========================================

@router.callback_query(F.data == "blocked_menu")
async def blocked_menu(c: CallbackQuery):

    await c.message.edit_text(
        "🚫 الكلمات الممنوعة\n\nإدارة الكلمات المحظورة.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="➕ إضافة كلمة",
                        callback_data="add_blocked"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="📋 عرض القائمة",
                        callback_data="list_blocked"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Statistics
# ==========================================

@router.callback_query(F.data == "stats_menu")
async def stats_menu(c: CallbackQuery):

    await c.message.edit_text(
        "📊 إحصائيات المجموعة\n\n"
        "سيتم عرض الإحصائيات الفعلية هنا لاحقًا.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Rules
# ==========================================

@router.callback_query(F.data == "rules_menu")
async def rules_menu(c: CallbackQuery):

    await c.message.edit_text(
        "📋 قوانين المجموعة\n\n"
        "إدارة قوانين المجموعة.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="✏️ تعديل القوانين",
                        callback_data="edit_rules"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Premium
# ==========================================

@router.callback_query(F.data == "premium_menu")
async def premium_menu(c: CallbackQuery):

    await c.message.edit_text(
        "💎 مزايا البريميوم\n\n"
        "صورة ترحيب - حماية متقدمة - إحصائيات موسعة.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Settings
# ==========================================

@router.callback_query(F.data == "settings_menu")
async def settings_menu(c: CallbackQuery):

    await c.message.edit_text(
        "⚙️ إعدادات المجموعة",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="admin_main"
                    )
                ]
            ]
        )
    )
