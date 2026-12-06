"""
Saqer Bot Owner Control Panel
Developed by Abu Waad - Haitham Saleh Sarhan
"""

from aiogram import Router, F
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from settings import ADMIN_ID
from analytics import stats_text
from backup import create_backup

router = Router()

# ==========================================
# Check Owner
# ==========================================

def is_owner(user_id):

    return int(user_id) == int(
        ADMIN_ID
    )

# ==========================================
# Owner Keyboard
# ==========================================

def owner_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[

            [
                InlineKeyboardButton(
                    text="📊 الإحصائيات",
                    callback_data="owner_stats"
                ),
                InlineKeyboardButton(
                    text="📢 البث",
                    callback_data="owner_broadcast"
                )
            ],

            [
                InlineKeyboardButton(
                    text="👥 المجموعات",
                    callback_data="owner_groups"
                ),
                InlineKeyboardButton(
                    text="👤 المستخدمون",
                    callback_data="owner_users"
                )
            ],

            [
                InlineKeyboardButton(
                    text="💎 البريميوم",
                    callback_data="owner_premium"
                ),
                InlineKeyboardButton(
                    text="💾 النسخ الاحتياطي",
                    callback_data="owner_backup"
                )
            ],

            [
                InlineKeyboardButton(
                    text="⚙️ الإعدادات",
                    callback_data="owner_settings"
                ),
                InlineKeyboardButton(
                    text="📝 السجلات",
                    callback_data="owner_logs"
                )
            ]
        ]
    )

# ==========================================
# Main Panel
# ==========================================

@router.callback_query(
    F.data == "owner_main"
)
async def owner_main(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    await c.message.edit_text(
        "👑 لوحة تحكم المطور\n\nاختر القسم المطلوب:",
        reply_markup=owner_keyboard()
    )

# ==========================================
# Statistics
# ==========================================

@router.callback_query(
    F.data == "owner_stats"
)
async def owner_stats(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    await c.message.edit_text(
        stats_text(),
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="owner_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Users
# ==========================================

@router.callback_query(
    F.data == "owner_users"
)
async def owner_users(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    await c.message.edit_text(
        "👤 إدارة المستخدمين\n\n"
        "سيتم تطوير هذا القسم لاحقاً.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="owner_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Groups
# ==========================================

@router.callback_query(
    F.data == "owner_groups"
)
async def owner_groups(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    await c.message.edit_text(
        "👥 إدارة المجموعات\n\n"
        "سيتم عرض المجموعات المسجلة هنا.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="owner_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Premium
# ==========================================

@router.callback_query(
    F.data == "owner_premium"
)
async def owner_premium(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    await c.message.edit_text(
        "💎 إدارة البريميوم\n\n"
        "إدارة اشتراكات المجموعات.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="owner_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Backup
# ==========================================

@router.callback_query(
    F.data == "owner_backup"
)
async def owner_backup(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    result = create_backup()

    await c.message.edit_text(
        f"💾 تم إنشاء نسخة احتياطية\n\n"
        f"📁 {result['backup_dir']}\n"
        f"📄 الملفات: {result['files']}",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="owner_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Broadcast
# ==========================================

@router.callback_query(
    F.data == "owner_broadcast"
)
async def owner_broadcast(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    await c.message.edit_text(
        "📢 نظام البث\n\n"
        "سيتم ربط البث الكامل في التحديث القادم.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="owner_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Logs
# ==========================================

@router.callback_query(
    F.data == "owner_logs"
)
async def owner_logs(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    await c.message.edit_text(
        "📝 سجل العمليات\n\n"
        "سيتم عرض آخر الأنشطة هنا.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="owner_main"
                    )
                ]
            ]
        )
    )

# ==========================================
# Settings
# ==========================================

@router.callback_query(
    F.data == "owner_settings"
)
async def owner_settings(
    c: CallbackQuery
):

    if not is_owner(
        c.from_user.id
    ):
        return

    await c.message.edit_text(
        "⚙️ إعدادات البوت",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔙 رجوع",
                        callback_data="owner_main"
                    )
                ]
            ]
        )
    )
