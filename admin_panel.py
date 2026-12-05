from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

# نستخدم ID المطور من متغيرات البيئة
import os
ADMIN_ID = int(os.environ.get("ADMIN_ID", "799886198"))

router = Router()

def owner_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 بث شامل للمستخدمين", callback_data="owner_bcast")],
        [InlineKeyboardButton(text="📊 إحصائيات البوت", callback_data="owner_stats")],
        [InlineKeyboardButton(text="💎 إدارة الاشتراكات", callback_data="owner_premium")],
        [InlineKeyboardButton(text="👥 جميع المجموعات", callback_data="owner_groups")]
    ])

@router.callback_query(F.data == "owner_main")
async def owner_main(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    await c.message.edit_text("👑 **لوحة تحكم المطور**\n\nاختر الإجراء:", reply_markup=owner_keyboard(), parse_mode="Markdown")

@router.callback_query(F.data == "owner_stats")
async def owner_stats(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    await c.message.edit_text("📊 **إحصائيات البوت**\n\n(سيتم إضافة الأرقام الحقيقية لاحقاً)", 
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="owner_main")]]), parse_mode="Markdown")

# (باقي أزرار المطور ستضاف هنا لاحقاً)
