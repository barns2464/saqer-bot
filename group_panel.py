from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums import ChatMemberStatus

router = Router()

def admin_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🦅 إدارة مجموعاتي", callback_data="list_groups")],
        [InlineKeyboardButton(text="🎧 الدعم الفني", url="https://t.me/yemen96")]
    ])

@router.callback_query(F.data == "admin_main")
async def admin_main(c: CallbackQuery):
    await c.message.edit_text("🦅 **لوحة تحكم المشرف**\n\nاختر مجموعتك لإدارتها:", reply_markup=admin_keyboard(), parse_mode="Markdown")

@router.callback_query(F.data == "list_groups")
async def list_groups(c: CallbackQuery):
    # (سيتم إضافة منطق جلب المجموعات الحقيقي هنا)
    await c.message.edit_text("🦅 اختر المجموعة:\n\n(سيتم عرض المجموعات هنا قريباً)", 
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="admin_main")]]))
