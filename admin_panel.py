import os, json
from datetime import datetime
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

ADMIN_ID = int(os.environ.get("ADMIN_ID", "799886198"))
router = Router()

# الحالات الخاصة بالبث
class AdminStates(StatesGroup):
    waiting_bcast_all = State()
    waiting_bcast_specific = State()

# ===== تصميم لوحة المطور (شبكة 2x2 احترافية) =====
def owner_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 الإعلانات والبث", callback_data="own_ads"),
         InlineKeyboardButton(text="📊 الإحصائيات", callback_data="own_stats")],
        
        [InlineKeyboardButton(text="💎 إدارة الاشتراكات", callback_data="own_premium"),
         InlineKeyboardButton(text="👥 المجموعات المسجلة", callback_data="own_groups")],
        
        [InlineKeyboardButton(text="⚙️ إعدادات البوت", callback_data="own_settings"),
         InlineKeyboardButton(text="🔙 القائمة الرئيسية", callback_data="owner_main")]
    ])

@router.callback_query(F.data == "owner_main")
async def owner_main(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID:
        await c.answer("⛔ للمالك فقط!", show_alert=True); return
    await c.message.edit_text("👑 **لوحة تحكم المطور**\n\nمرحباً بك. اختر القسم الذي تريد إدارته:", reply_markup=owner_keyboard(), parse_mode="Markdown")

# ===== قسم الإعلانات (البث) =====
@router.callback_query(F.data == "own_ads")
async def own_ads(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 بث لجميع المستخدمين", callback_data="bcast_all")],
        [InlineKeyboardButton(text="📁 بث لمجموعة محددة", callback_data="bcast_group")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="owner_main")]
    ])
    await c.message.edit_text("📢 **قسم الإعلانات**\n\nاختر نوع البث:", reply_markup=kb, parse_mode="Markdown")

@router.callback_query(F.data == "bcast_all")
async def bcast_all(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await state.set_state(AdminStates.waiting_bcast_all)
    await c.message.edit_text("📢 **بث شامل**\n\nأرسل الآن الرسالة (نص، صورة، فيديو) التي تريد إرسالها لجميع مستخدمي البوت:")

@router.message(AdminStates.waiting_bcast_all)
async def process_bcast_all(m: Message, state: FSMContext):
    await state.clear()
    # هنا يتم إرسال الرسالة لجميع المستخدمين (سيتم ربطها بقاعدة البيانات لاحقاً)
    await m.answer("✅ تم استلام الرسالة وجاري إرسالها لجميع المستخدمين (الميزة قيد التفعيل).")

# ===== قسم الإحصائيات =====
@router.callback_query(F.data == "own_stats")
async def own_stats(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    # قراءة الإحصائيات
    try:
        users = len(json.load(open("users.json", encoding="utf-8")))
    except: users = 0
    try:
        groups = len(json.load(open("groups.json", encoding="utf-8")))
    except: groups = 0
    
    txt = (
        f"📊 **إحصائيات البوت العامة**\n\n"
        f"👥 إجمالي المستخدمين: `{users}`\n"
        f"📁 إجمالي المجموعات: `{groups}`\n"
        f"⚡ حالة الخادم: يعمل بكفاءة 24/7\n"
        f"🌐 السيرفر: Railway Cloud\n"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="owner_main")]])
    await c.message.edit_text(txt, reply_markup=kb, parse_mode="Markdown")

# ===== إدارة الاشتراكات =====
@router.callback_query(F.data == "own_premium")
async def own_premium(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 مراجعة الإيصالات", callback_data="review_receipts")],
        [InlineKeyboardButton(text="🎁 منح اشتراك يدوي", callback_data="grant_premium")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="owner_main")]
    ])
    await c.message.edit_text("💎 **إدارة الاشتراكات والبريميوم**\n\nاختر الإجراء:", reply_markup=kb, parse_mode="Markdown")

# ===== قائمة المجموعات =====
@router.callback_query(F.data == "own_groups")
async def own_groups(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    try:
        groups = json.load(open("groups.json", encoding="utf-8"))
        txt = "👥 **المجموعات المسجلة في البوت:**\n\n"
        if not groups:
            txt += "لا توجد مجموعات مسجلة حتى الآن."
        else:
            for i, gid in enumerate(list(groups.keys())[:20], 1):
                txt += f"{i}. 🆔 `{gid}`\n"
            if len(groups) > 20:
                txt += f"\n... و {len(groups) - 20} مجموعة أخرى."
    except:
        txt = "⚠️ لا توجد بيانات."
    
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="owner_main")]])
    await c.message.edit_text(txt, reply_markup=kb, parse_mode="Markdown")

# ===== إعدادات البوت =====
@router.callback_query(F.data == "own_settings")
async def own_settings(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔗 القناة الإجبارية", callback_data="set_mandatory")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="owner_main")]
    ])
    await c.message.edit_text("⚙️ **إعدادات البوت العامة**\n\nمن هنا تتحكم بإعدادات البوت التي تظهر لجميع المشرفين:", reply_markup=kb, parse_mode="Markdown")
