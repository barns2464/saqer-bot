import os, json, asyncio, logging, random
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, ChatPermissions, ChatMemberUpdated
from aiogram.filters import Command, CommandStart
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ChatMemberStatus
from flask import Flask
from threading import Thread
from pathlib import Path
from group_store import GroupStore

# ===== الإعدادات الأساسية =====
logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9190770618:AAG9KxQsmbM2u9iROxStqdpQ8hlhHBg-0EY").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "9190770618"))
if not BOT_TOKEN: raise ValueError("❌ BOT_TOKEN مفقود!")

DEVELOPER = "@yemen96"
CHANNEL = "@abuwaadStore"

# ===== تشغيل سيرفر Flask لـ Railway =====
app = Flask(__name__)
@app.route("/health")
def health(): return {"status": "ok"}
def run_flask(): app.run(host="0.0.0.0", port=8080)

# ===== إدارة البيانات =====
def load_json(f):
    if os.path.exists(f):
        with open(f, "r", encoding="utf-8") as file: return json.load(file)
    return {}

def save_json(f, d):
    with open(f, "w", encoding="utf-8") as file: json.dump(d, file, ensure_ascii=False, indent=2)

store = GroupStore(Path("groups.json"))
users_db = load_json("users.json") # لحفظ عدد المستخدمين
premium_db = load_json("premium.json")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)

# ===== الحالات (States) =====
class S(StatesGroup):
    ads_target = State()
    ads_content = State()
    support = State()
    set_rules = State()

# ===== دوال مساعدة =====
def is_admin(m):
    return m.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]

async def get_mem(cid, uid):
    try: return await bot.get_chat_member(cid, uid)
    except: return None

def main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🦅 لوحة المجموعات", callback_data="panel_groups"),
         InlineKeyboardButton(text="📢 الإعلانات والبث", callback_data="panel_ads")],
        [InlineKeyboardButton(text="📊 الإحصائيات", callback_data="panel_stats"),
         InlineKeyboardButton(text="🛡️ الحماية والقوانين", callback_data="panel_protection")],
        [InlineKeyboardButton(text="🕋 مواقيت الصلاة", callback_data="panel_prayer"),
         InlineKeyboardButton(text="🎮 الألعاب والنقاط", callback_data="panel_games")],
        [InlineKeyboardButton(text="💎 الاشتراكات", callback_data="panel_sub"),
         InlineKeyboardButton(text="🎧 الدعم الفني", callback_data="panel_support")],
        [InlineKeyboardButton(text="📢 قناتنا", url="https://t.me/abuwaadStore"),
         InlineKeyboardButton(text="👨‍💻 المطور", url="https://t.me/yemen96")]
    ])

# ===== أوامر البداية =====
@router.message(CommandStart())
async def start(m: Message):
    uid = str(m.from_user.id)
    if uid not in users_db:
        users_db[uid] = {"name": m.from_user.first_name, "join_date": str(datetime.now())}
        save_json("users.json", users_db)
        
    txt = (
        f"🦅 أهلاً بك {m.from_user.first_name}!\n\n"
        f"مرحباً بك في **بوت الصقر العالمي** - المنصة المتكاملة لإدارة المجموعات.\n\n"
        f"اختر القسم الذي تريده من القائمة أدناه:"
    )
    await m.answer(txt, reply_markup=main_keyboard(), parse_mode="Markdown")

@router.callback_query(F.data == "back_main")
async def back_main(c: CallbackQuery):
    await c.message.edit_text("🦅 القائمة الرئيسية:", reply_markup=main_keyboard())

# ===== قسم الإحصائيات =====
@router.callback_query(F.data == "panel_stats")
async def stats_panel(c: CallbackQuery):
    total_users = len(users_db)
    total_groups = len(store.list_groups())
    txt = (
        f"📊 **إحصائيات البوت**\n\n"
        f"👥 إجمالي المستخدمين: {total_users}\n"
        f"📁 المجموعات المسجلة: {total_groups}\n"
        f"⚡ الحالة: يعمل بنجاح 24/7\n"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]])
    await c.message.edit_text(txt, reply_markup=kb, parse_mode="Markdown")

# ===== قسم الإعلانات (بث شامل) =====
@router.callback_query(F.data == "panel_ads")
async def ads_panel(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID:
        await c.answer("⛔ للمالك فقط!", show_alert=True); return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 بث لجميع مستخدمي البوت", callback_data="ads_users")],
        [InlineKeyboardButton(text="👥 بث لمجموعة محددة", callback_data="ads_groups")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]
    ])
    await c.message.edit_text("📢 **قسم الإعلانات**\n\nاختر نوع البث:", reply_markup=kb)

@router.callback_query(F.data == "ads_users")
async def ads_users(c: CallbackQuery, state: FSMContext):
    await state.set_state(S.ads_content)
    await state.update_data(target="users")
    await c.message.edit_text("📢 أرسل المحتوى (نص، صورة، فيديو) لبثه لجميع المستخدمين:")

@router.message(S.ads_content)
async def handle_ads(m: Message, state: FSMContext):
    data = await state.get_data()
    target = data.get("target")
    await state.clear()
    
    await m.answer("⏳ جاري الإرسال...")
    sent, fail = 0, 0
    
    if target == "users":
        for uid in users_db.keys():
            try:
                await m.copy_to(chat_id=int(uid)); sent += 1
                await asyncio.sleep(0.05) # تجنب الحظر
            except: fail += 1
    await m.answer(f"✅ تم الإرسال بنجاح: {sent}\n❌ فشل: {fail}")

# ===== لوحة المجموعات (تلقائية) =====
@router.callback_query(F.data == "panel_groups")
async def groups_panel(c: CallbackQuery):
    groups = store.list_groups()
    if not groups:
        await c.message.edit_text("⚠️ لم تتم إضافة البوت لأي مجموعة بعد!\nأضفه كمسؤول أولاً.", 
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))
        return

    kb = []
    for gid, g in groups.items():
        kb.append([InlineKeyboardButton(text=f"👥 مجموعة {gid}", callback_data=f"mng_{gid}")])
    kb.append([InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")])
    
    await c.message.edit_text("🦅 اختر المجموعة للإدارة:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@router.callback_query(F.data.startswith("mng_"))
async def manage_group(c: CallbackQuery):
    gid = int(c.data.split("_")[1])
    g = store.get_group_settings(gid)
    txt = (
        f"🦅 **إدارة المجموعة {gid}**\n\n"
        f"💬 رسائل: {g['stats']['messages']}\n"
        f"⚠️ تحذيرات: {g['stats']['warnings']}\n"
        f"👋 الترحيب: {'✅' if g['welcome_enabled'] else '❌'}\n"
        f"🔗 حذف الروابط: {'✅' if g['links_enabled'] else '❌'}\n"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👋 الترحيب", callback_data=f"tog_welcome_{gid}"),
         InlineKeyboardButton(text="🔗 الروابط", callback_data=f"tog_links_{gid}")],
        [InlineKeyboardButton(text="📜 القوانين", callback_data=f"set_rules_{gid}"),
         InlineKeyboardButton(text="🔙 رجوع", callback_data="panel_groups")]
    ])
    await c.message.edit_text(txt, reply_markup=kb, parse_mode="Markdown")

@router.callback_query(F.data.startswith("tog_welcome_"))
async def tog_welcome(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "welcome_enabled", not g['welcome_enabled'])
    await c.answer("✅ تم التغيير")
    await manage_group(c)

@router.callback_query(F.data.startswith("tog_links_"))
async def tog_links(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "links_enabled", not g['links_enabled'])
    await c.answer("✅ تم التغيير")
    await manage_group(c)

@router.callback_query(F.data.startswith("set_rules_"))
async def set_rules_prompt(c: CallbackQuery, state: FSMContext):
    gid = int(c.data.split("_")[2])
    await state.update_data(gid=gid)
    await state.set_state(S.set_rules)
    await c.message.edit_text("📜 أرسل القوانين الجديدة لهذه المجموعة:")

@router.message(S.set_rules)
async def save_rules(m: Message, state: FSMContext):
    data = await state.get_data()
    gid = data.get("gid")
    store.set_group_setting(gid, "rules", m.text)
    await m.answer("✅ تم حفظ القوانين!")
    await state.clear()

# ===== الأقسام قيد التطوير (واجهات فقط) =====
@router.callback_query(F.data == "panel_protection")
async def prot(c: CallbackQuery):
    await c.message.edit_text("🛡️ قسم الحماية المتقدم (قريباً)", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))

@router.callback_query(F.data == "panel_prayer")
async def pray(c: CallbackQuery):
    await c.message.edit_text("🕋 مواقيت الصلاة (قريباً)", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))

@router.callback_query(F.data == "panel_games")
async def games(c: CallbackQuery):
    await c.message.edit_text("🎮 الألعاب (قريباً)", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))

@router.callback_query(F.data == "panel_sub")
async def sub(c: CallbackQuery):
    await c.message.edit_text("💎 الاشتراكات (قريباً)", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))

@router.callback_query(F.data == "panel_support")
async def sup(c: CallbackQuery, state: FSMContext):
    await state.set_state(S.support)
    await c.message.edit_text("🎧 أرسل مشكلتك للمطور:", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))

@router.message(S.support)
async def save_support(m: Message, state: FSMContext):
    await bot.send_message(ADMIN_ID, f"🎫 دعم فني من {m.from_user.first_name}:\n{m.text}")
    await m.answer("✅ تم الإرسال!")
    await state.clear()

# ===== حماية المجموعات (حذف الروابط) =====
@router.message(F.chat.type.in_(["group", "supergroup"]) & F.text)
async def protect_group(m: Message):
    g = store.get_group_settings(m.chat.id)
    store.increment_stat(m.chat.id, "messages")
    
    if m.from_user.id == bot.id: return
    mem = await get_mem(m.chat.id, m.from_user.id)
    if mem and is_admin(mem): return # المشرفون معفيون

    if g['links_enabled']:
        txt = m.text.lower()
        if any(x in txt for x in ["http://", "https://", "t.me/"]):
            try:
                await m.delete()
                store.increment_stat(m.chat.id, "links_deleted")
                warn = await m.answer(f"⚠️ {m.from_user.first_name} الروابط ممنوعة!")
                await asyncio.sleep(5)
                await warn.delete()
            except: pass

# ===== تشغيل البوت =====
async def main():
    logging.info("🦅 بدء بوت الصقر العالمي...")
    Thread(target=run_flask, daemon=True).start()
    logging.info("🌐 Health OK")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
