import os, json, asyncio, logging
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message, CallbackQuery, LabeledPrice, InlineKeyboardMarkup, InlineKeyboardButton, ChatPermissions, ChatMemberUpdated
from aiogram.filters import Command, CommandStart
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ChatMemberStatus
from flask import Flask
from threading import Thread
from pathlib import Path
from group_store import GroupStore

# ===== الإعدادات =====
logging.basicConfig(level=logging.INFO)
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9190770618:AAG9KxQsmbM2u9iROxStqdpQ8hlhHBg-0EY").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "799886198"))
if not BOT_TOKEN: raise ValueError("❌ BOT_TOKEN مفقود!")

app = Flask(__name__)
@app.route("/health")
def health(): return {"status": "ok"}
def run_flask(): app.run(host="0.0.0.0", port=8080)

def load_json(f):
    if os.path.exists(f):
        with open(f, "r", encoding="utf-8") as file: return json.load(file)
    return {}

def save_json(f, d):
    with open(f, "w", encoding="utf-8") as file: json.dump(d, file, ensure_ascii=False, indent=2)

store = GroupStore(Path("groups.json"))
groups_premium = load_json("groups_premium.json")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)

class S(StatesGroup):
    set_rules = State()
    payment_proof = State()

# ===== دوال مساعدة =====
def is_admin(m):
    return m.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]

async def get_mem(cid, uid):
    try: return await bot.get_chat_member(cid, uid)
    except: return None

def get_group_sub(gid):
    gid = str(gid)
    if gid not in groups_premium:
        groups_premium[gid] = {"type": "trial", "expire": (datetime.now() + timedelta(days=3)).timestamp()}
        save_json("groups_premium.json", groups_premium)
    return groups_premium[gid]

def is_premium(gid):
    sub = get_group_sub(gid)
    return datetime.now().timestamp() < sub["expire"]

# ===== لوحة التحكم الرئيسية للمشرف =====
def admin_main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🦅 إدارة مجموعاتي", callback_data="list_groups")],
        [InlineKeyboardButton(text="📢 الإعلانات والبث", callback_data="panel_ads"),
         InlineKeyboardButton(text="📊 الإحصائيات", callback_data="panel_stats")],
        [InlineKeyboardButton(text="👨‍💻 المطور", url="https://t.me/yemen96")]
    ])

@router.message(CommandStart())
async def start(m: Message):
    # اللوحة الرئيسية التي تظهر للمشرف في الخاص
    txt = (
        f"🦅 **مرحباً بك في لوحة تحكم المشرف**\n\n"
        f"أهلاً {m.from_user.first_name}!\n"
        f"من هنا يمكنك إدارة مجموعاتك، تفعيل الحماية، وترقية الاشتراك.\n\n"
        f"اختر القسم أدناه:"
    )
    await m.answer(txt, reply_markup=admin_main_keyboard(), parse_mode="Markdown")

@router.callback_query(F.data == "back_main")
async def back_main(c: CallbackQuery):
    await c.message.edit_text("🦅 **لوحة تحكم المشرف:**", reply_markup=admin_main_keyboard(), parse_mode="Markdown")

# ===== قائمة المجموعات (تلقائية) =====
@router.callback_query(F.data == "list_groups")
async def list_groups(c: CallbackQuery):
    groups = store.list_groups()
    if not groups:
        await c.message.edit_text("⚠️ أضف البوت لمجموعتك أولاً كمسؤول، ثم عد هنا.", 
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))
        return

    kb = []
    # عرض المجموعات التي المستخدم مشرف فيها
    for gid in groups.keys():
        mem = await get_mem(int(gid), c.from_user.id)
        if mem and is_admin(mem):
            kb.append([InlineKeyboardButton(text=f"👥 إدارة المجموعة {gid}", callback_data=f"mng_{gid}")])
    
    kb.append([InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")])
    
    if len(kb) == 1:
        await c.message.edit_text("⚠️ أنت لست مشرفاً في أي مجموعة مسجلة.", 
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))
    else:
        await c.message.edit_text("🦅 اختر المجموعة التي تريد إدارتها:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

# ===== إدارة المجموعة المحددة =====
@router.callback_query(F.data.startswith("mng_"))
async def manage_group(c: CallbackQuery):
    gid = int(c.data.split("_")[1])
    
    # التحقق من الإشراف
    mem = await get_mem(gid, c.from_user.id)
    if not mem or not is_admin(mem):
        await c.answer("⛔ لست مشرفاً هنا!", show_alert=True); return

    g = store.get_group_settings(gid)
    sub = get_group_sub(gid)
    is_prem = is_premium(gid)
    
    status = "💎 مدفوع (Premium)" if sub["type"] == "premium" else "⏳ تجريبي"
    if not is_prem: status = "🔴 منتهي"

    txt = (
        f"🦅 **إدارة المجموعة {gid}**\n\n"
        f"💳 **حالة الاشتراك:** {status}\n"
        f"📅 ينتهي في: {datetime.fromtimestamp(sub['expire']).strftime('%Y-%m-%d')}\n\n"
        f"⚙️ **الإعدادات:**\n"
        f"👋 ترحيب: {'✅' if g['welcome_enabled'] else '❌'}\n"
        f"🔗 حذف روابط: {'✅' if g['links_enabled'] else '❌'}\n"
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 ترقية الاشتراك", callback_data=f"upg_{gid}")],
        [InlineKeyboardButton(text="👋 الترحيب", callback_data=f"tog_welcome_{gid}"),
         InlineKeyboardButton(text="🔗 الروابط", callback_data=f"tog_links_{gid}")],
        [InlineKeyboardButton(text="📜 القوانين", callback_data=f"set_rules_{gid}"),
         InlineKeyboardButton(text="🔙 رجوع", callback_data="list_groups")]
    ])
    await c.message.edit_text(txt, reply_markup=kb, parse_mode="Markdown")

# ===== ترقية الاشتراك (دفع) =====
@router.callback_query(F.data.startswith("upg_"))
async def upgrade(c: CallbackQuery):
    gid = int(c.data.split("_")[1])
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ دفع بنجوم تيليجرام (فوري)", callback_data=f"pay_tg_{gid}")],
        [InlineKeyboardButton(text="💵 دفع عبر محفظة (تحويل يدوي)", callback_data=f"pay_ew_{gid}")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data=f"mng_{gid}")]
    ])
    await c.message.edit_text("💳 **اختر طريقة الدفع**\n\n• الاشتراك الشهري: 500 نجمة (أو 5$)\n• يفتح جميع الميزات المتقدمة.", reply_markup=kb)

@router.callback_query(F.data.startswith("pay_tg_"))
async def pay_tg(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    await bot.send_invoice(
        chat_id=c.message.chat.id, title=f"اشتراك شهر - مجموعة {gid}",
        description="تفعيل باقة Premium لمدة 30 يوماً", payload=f"prem_group_{gid}",
        provider_token="", currency="XTR", prices=[LabeledPrice(label="اشتراك", amount=500)]
    )

@router.message(F.successful_payment)
async def on_pay(m: Message):
    parts = m.successful_payment.invoice_payload.split("_")
    if parts[0] == "prem" and parts[1] == "group":
        gid = parts[2]
        groups_premium[gid] = {"type": "premium", "expire": (datetime.now() + timedelta(days=30)).timestamp()}
        save_json("groups_premium.json", groups_premium)
        await m.answer(f"🎉 **تم ترقية المجموعة بنجاح!**")

@router.callback_query(F.data.startswith("pay_ew_"))
async def pay_ew(c: CallbackQuery, state: FSMContext):
    gid = int(c.data.split("_")[2])
    await state.update_data(gid=gid)
    await state.set_state(S.payment_proof)
    txt = (
        "💵 **الدفع عبر المحافظ**\n\n"
        "حول 5$ إلى:\n📱 جيب: 777123456\n\n"
        "بعد التحويل، **أرسل صورة الإيصال هنا**."
    )
    await c.message.edit_text(txt, parse_mode="Markdown")

@router.message(S.payment_proof, F.photo)
async def receive_proof(m: Message, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid"); await state.clear()
    try:
        await bot.send_photo(ADMIN_ID, m.photo[-1].file_id, caption=f"💵 إيصال لترقية مجموعة {gid}\n👤 المشرف: {m.from_user.first_name}")
        await m.answer("✅ تم استلام الإيصال! سيتم التفعيل قريباً.")
    except: await m.answer("❌ حدث خطأ.")

# ===== أزرار التفعيل (محمية بنظام الاشتراك) =====
@router.callback_query(F.data.startswith("tog_welcome_"))
async def tog_welcome(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    if not is_premium(gid):
        await c.answer("⛔ هذه الميزة للمشتركين فقط! يرجى الترقية.", show_alert=True); return
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "welcome_enabled", not g['welcome_enabled'])
    await c.answer("✅ تم التغيير"); await manage_group(c)

@router.callback_query(F.data.startswith("tog_links_"))
async def tog_links(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    if not is_premium(gid):
        await c.answer("⛔ هذه الميزة للمشتركين فقط! يرجى الترقية.", show_alert=True); return
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "links_enabled", not g['links_enabled'])
    await c.answer("✅ تم التغيير"); await manage_group(c)

@router.callback_query(F.data.startswith("set_rules_"))
async def set_rules_prompt(c: CallbackQuery, state: FSMContext):
    gid = int(c.data.split("_")[2])
    if not is_premium(gid):
        await c.answer("⛔ للمشتركين فقط!", show_alert=True); return
    await state.update_data(gid=gid); await state.set_state(S.set_rules)
    await c.message.edit_text("📜 أرسل القوانين الجديدة:")

@router.message(S.set_rules)
async def save_rules(m: Message, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    store.set_group_setting(gid, "rules", m.text)
    await m.answer("✅ تم حفظ القوانين!"); await state.clear()

# ===== الإعلانات (للمالك فقط) =====
@router.callback_query(F.data == "panel_ads")
async def panel_ads(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID:
        await c.answer("⛔ للمالك فقط!", show_alert=True); return
    await c.message.edit_text("📢 قسم الإعلانات (قريباً)", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))

@router.callback_query(F.data == "panel_stats")
async def panel_stats(c: CallbackQuery):
    await c.message.edit_text("📊 قسم الإحصائيات (قريباً)", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))

# ===== تشغيل =====
async def main():
    logging.info("🦅 بدء البوت...")
    Thread(target=run_flask, daemon=True).start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
