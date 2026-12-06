import os, json, asyncio
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

ADMIN_ID = int(os.environ.get("ADMIN_ID", "799886198"))
router = Router()

class AdminStates(StatesGroup):
    bcast_content = State()

def owner_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 الإعلانات والبث", callback_data="own_ads"),
         InlineKeyboardButton(text="📊 الإحصائيات", callback_data="own_stats")],
        [InlineKeyboardButton(text="💎 إدارة الاشتراكات", callback_data="own_premium"),
         InlineKeyboardButton(text="👥 المجموعات المسجلة", callback_data="own_groups")],
        [InlineKeyboardButton(text="⚙️ إعدادات البوت", callback_data="own_settings")]
    ])

@router.callback_query(F.data == "owner_main")
async def owner_main(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    txt = (
        "👑 **لوحة تحكم المطور**\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "مرحباً بك أيها المطور. من هنا يمكنك التحكم الكامل بالبوت:\n\n"
        "📢 **الإعلانات:** بث رسائل لجميع المستخدمين.\n"
        "📊 **الإحصائيات:** متابعة نمو البوت.\n"
        "💎 **الاشتراكات:** إدارة اشتراكات المشرفين.\n\n"
        "👇 *اختر القسم الذي تريد إدارته:*"
    )
    await c.message.edit_text(txt, reply_markup=owner_keyboard(), parse_mode="Markdown")

@router.callback_query(F.data == "own_ads")
async def own_ads(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await state.set_state(AdminStates.bcast_content)
    await c.message.edit_text("📢 **بث شامل**\n\nأرسل الآن الرسالة (نص، صورة، فيديو) لبثها لجميع المستخدمين:")

@router.message(AdminStates.bcast_content)
async def do_bcast(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("⏳ جاري البث لجميع المستخدمين...")
    # هنا سنستخدم ملف broadcast.py الذي أنشأته لاحقاً
    try:
        from database import db
        users = db.get_all_users()
    except: users = {}
    
    sent, fail = 0, 0
    for uid in users.keys():
        try:
            await m.copy_to(int(uid)); sent += 1
            await asyncio.sleep(0.05)
        except: fail += 1
    await m.answer(f"✅ **اكتمل البث**\n\nنجح: {sent}\nفشل: {fail}")

@router.callback_query(F.data == "own_stats")
async def own_stats(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    try:
        from database import db
        stats = db.get_stats()
    except: stats = {"users": 0, "groups": 0}

    txt = (
        "📊 **إحصائيات البوت العامة**\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"👥 **المستخدمين:** `{stats.get('users', 0)}`\n"
        f"📁 **المجموعات:** `{stats.get('groups', 0)}`\n"
        f"⚡ **الحالة:** يعمل 24/7\n"
    )
    await c.message.edit_text(txt, reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="owner_main")]]), parse_mode="Markdown")

@router.callback_query(F.data.in_(["own_premium", "own_groups", "own_settings"]))
async def own_placeholder(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    await c.answer("🚧 هذا القسم قيد التطوير، سيتم ربطه بملف database.py قريباً!", show_alert=True)
