import os, json, asyncio, logging
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message, CallbackQuery, LabeledPrice, InlineKeyboardMarkup, InlineKeyboardButton, ChatPermissions
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ChatMemberStatus
from flask import Flask
from threading import Thread
from pathlib import Path
from group_store import GroupStore

logging.basicConfig(level=logging.INFO)
BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

DEVELOPER = "@yemen96"
WHATSAPP = "777680353"
CHANNEL = "@abuwaadStore"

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

premium = load_json("premium.json")
tickets = load_json("tickets.json")
reminders = load_json("reminders.json")
store = GroupStore(Path("groups.json"))

def save_all():
    save_json("premium.json", premium)
    save_json("tickets.json", tickets)
    save_json("reminders.json", reminders)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)

class S(StatesGroup):
    broadcast = State()
    support = State()
    set_rules = State()
    set_channel = State()
    poll_q = State()
    poll_o = State()
    panel_group = State()
    private_msg_uid = State()
    private_msg_text = State()

def is_admin(m):
    return m.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]

async def get_mem(cid, uid):
    try: return await bot.get_chat_member(cid, uid)
    except: return None

def main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🦅 لوحة تحكم المجموعة", callback_data="main_panel")],
        [InlineKeyboardButton(text="👑 لوحة المالك", callback_data="main_owner")],
        [InlineKeyboardButton(text="💎 الاشتراكات", callback_data="main_sub")],
        [InlineKeyboardButton(text="🎧 الدعم الفني", callback_data="main_support")],
        [InlineKeyboardButton(text="📢 قناتنا", url="https://t.me/abuwaadStore")],
        [InlineKeyboardButton(text="👨‍💻 المطور", url="https://t.me/yemen96")]
    ])

@router.message(Command("start"))
async def start(m: Message):
    txt = (
        f"🦅 أهلاً بك {m.from_user.mention}!\n\n"
        f"مرحباً بك في بوت الصقر - منصة إدارة المجموعات العربية\n\n"
        f"✨ الميزات:\n"
        f"• حماية المجموعات من الروابط والسبام\n"
        f"• كابتشا ذكية ضد البوتات\n"
        f"• قناة إجبارية للاشتراك\n"
        f"• نظام تحذيرات وطرد تلقائي\n"
        f"• لوحة تحكم كاملة\n"
        f"• بث شامل وإحصائيات\n"
        f"• رسائل خاصة وجماعية\n"
        f"• تذكيرات مجدولة\n"
        f"• اشتراكات بريميوم بنجوم تليجرام\n\n"
        f"📢 قناتنا: {CHANNEL}\n"
        f"👨‍💻 المطور: {DEVELOPER}\n"
        f"📱 واتساب: {WHATSAPP}\n\n"
        f"اختر من القائمة أدناه:"
    )
    await m.answer(txt, reply_markup=main_keyboard())

@router.message(Command("help"))
async def help_cmd(m: Message):
    txt = (
        "📋 الأوامر المتاحة:\n\n"
        "/start - القائمة الرئيسية\n"
        "/help - هذه المساعدة\n"
        "/id - معرفك الرقمي\n\n"
        "🛡️ أوامر المجموعات (للإضافة):\n"
        "أضف البوت كمشرف في مجموعتك\n"
        "واستخدم الأزرار في القائمة الرئيسية\n\n"
        f"👨‍💻 المطور: {DEVELOPER}\n"
        f"📱 واتساب: {WHATSAPP}"
    )
    await m.answer(txt)

@router.message(Command("id"))
async def id_cmd(m: Message):
    await m.answer(f"🆔 معرفك: `{m.from_user.id}`\n\n📱 يوزرك: @{m.from_user.username or 'لا يوجد'}", parse_mode="Markdown")

# ===== القائمة الرئيسية =====
@router.callback_query(F.data == "main_panel")
async def main_panel(c: CallbackQuery):
    txt = "🦅 لوحة تحكم المجموعة\n\nأرسل معرف المجموعة (Group ID) التي تريد التحكم بها.\n\n💡 للحصول على المعرف:\n1. أضف البوت لمجموعتك\n2. أرسل /id في المجموعة\n3. انسخ الرقم وأرسله هنا"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 القائمة الرئيسية", callback_data="back_main")]
    ])
    await c.message.edit_text(txt, reply_markup=kb)
    await c.message.answer("⌨️ الآن أرسل معرف المجموعة (رقم يبدأ بـ -100):")

@router.message(F.text & ~F.text.startswith("/"))
async def handle_group_id(m: Message, state: FSMContext):
    s = await state.get_state()
    if s == "waiting_group_id":
        try:
            gid = int(m.text)
            mem = await get_mem(gid, m.from_user.id)
            if not mem or not is_admin(mem):
                await m.answer("⛔ يجب أن تكون مشرفاً في هذه المجموعة!")
                return
            await show_group_panel(m, gid, state)
        except:
            await m.answer("❌ معرف غير صالح! أرسل رقماً صحيحاً.")

async def show_group_panel(m, gid, state):
    await state.update_data(gid=gid)
    g = store.get_group_settings(gid)
    txt = (
        f"🦅 لوحة تحكم المجموعة\n\n"
        f"📊 الإحصائيات:\n"
        f"💬 رسائل: {g['stats']['messages']}\n"
        f"🔗 روابط محذوفة: {g['stats']['links_deleted']}\n"
        f"⚠️ تحذيرات: {g['stats']['warnings']}\n"
        f"🚫 مطرودون: {g['stats']['kicks']}\n"
        f"👥 أعضاء جدد: {g['stats']['new_members']}\n\n"
        f"⚙️ الإعدادات الحالية:\n"
        f"👋 ترحيب: {'✅' if g['welcome_enabled'] else '❌'}\n"
        f"✅ كابتشا: {'✅' if g['captcha_enabled'] else '❌'}\n"
        f"🔗 حذف روابط: {'✅' if g['links_enabled'] else '❌'}\n"
        f"🔗 قناة إجبارية: {g.get('mandatory_channel') or '❌'}\n"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👋 الترحيب", callback_data="gp_welcome"),
         InlineKeyboardButton(text="✅ الكابتشا", callback_data="gp_captcha")],
        [InlineKeyboardButton(text="🔗 الروابط", callback_data="gp_links"),
         InlineKeyboardButton(text="📢 القناة", callback_data="gp_channel")],
        [InlineKeyboardButton(text="📜 القوانين", callback_data="gp_rules"),
         InlineKeyboardButton(text="⚠️ التحذيرات", callback_data="gp_warn")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]
    ])
    await m.answer(txt, reply_markup=kb)

@router.callback_query(F.data == "gp_welcome")
async def gp_welcome(c: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    gid = data.get("gid")
    if not gid:
        await c.answer("⚠️ اختر مجموعة أولاً!", show_alert=True); return
    g = store.get_group_settings(gid)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{'إيقاف' if g['welcome_enabled'] else 'تفعيل'} الترحيب", callback_data="tog_welcome")],
        [InlineKeyboardButton(text="تغيير رسالة الترحيب", callback_data="chg_welcome")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_panel")]
    ])
    await c.message.edit_text(f"👋 الترحيب: {'✅' if g['welcome_enabled'] else '❌'}\n\nالرسالة:\n{g['welcome_message']}", reply_markup=kb)

@router.callback_query(F.data == "tog_welcome")
async def tog_welcome(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "welcome_enabled", not g['welcome_enabled'])
    await c.answer("✅ تم", show_alert=True); await gp_welcome(c, state)

@router.callback_query(F.data == "chg_welcome")
async def chg_welcome(c: CallbackQuery, state: FSMContext):
    await state.set_state("waiting_welcome_msg")
    await c.message.edit_text("📝 أرسل رسالة الترحيب الجديدة:")

@router.message(F.text & ~F.text.startswith("/"))
async def handle_welcome(m: Message, state: FSMContext):
    s = await state.get_state()
    if s == "waiting_welcome_msg":
        data = await state.get_data(); gid = data.get("gid")
        store.set_group_setting(gid, "welcome_message", m.text)
        await m.answer("✅ تم حفظ رسالة الترحيب!")
        await state.clear()

@router.callback_query(F.data == "gp_captcha")
async def gp_captcha(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    if not gid:
        await c.answer("⚠️ اختر مجموعة أولاً!", show_alert=True); return
    g = store.get_group_settings(gid)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{'إيقاف' if g['captcha_enabled'] else 'تفعيل'} الكابتشا", callback_data="tog_captcha")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_panel")]
    ])
    await c.message.edit_text(f"✅ الكابتشا: {'✅' if g['captcha_enabled'] else '❌'}\n⏰ الوقت: {g['captcha_timeout_seconds']//60} دقيقة\n📝 النص: {g['captcha_button_text']}", reply_markup=kb)

@router.callback_query(F.data == "tog_captcha")
async def tog_captcha(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "captcha_enabled", not g['captcha_enabled'])
    await c.answer("✅ تم", show_alert=True); await gp_captcha(c, state)

@router.callback_query(F.data == "gp_links")
async def gp_links(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    if not gid:
        await c.answer("⚠️ اختر مجموعة أولاً!", show_alert=True); return
    g = store.get_group_settings(gid)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{'إيقاف' if g['links_enabled'] else 'تفعيل'} حذف الروابط", callback_data="tog_links")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_panel")]
    ])
    await c.message.edit_text(f"🔗 حذف الروابط التلقائي: {'✅' if g['links_enabled'] else '❌'}\n\nيتم حذف أي رسالة تحتوي على روابط http/https/t.me تلقائياً", reply_markup=kb)

@router.callback_query(F.data == "tog_links")
async def tog_links(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "links_enabled", not g['links_enabled'])
    await c.answer("✅ تم", show_alert=True); await gp_links(c, state)

@router.callback_query(F.data == "gp_channel")
async def gp_channel(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    if not gid:
        await c.answer("⚠️ اختر مجموعة أولاً!", show_alert=True); return
    g = store.get_group_settings(gid)
    ch = g.get("mandatory_channel") or "❌ لا توجد"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="تغيير القناة", callback_data="chg_channel")],
        [InlineKeyboardButton(text="إزالة القناة", callback_data="rm_channel")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_panel")]
    ])
    await c.message.edit_text(f"📢 القناة الإجبارية: {ch}\n\nيجب على الأعضاء الجدد الاشتراك في القناة قبل الكتابة", reply_markup=kb)

@router.callback_query(F.data == "chg_channel")
async def chg_channel(c: CallbackQuery, state: FSMContext):
    await state.set_state("waiting_channel")
    await c.message.edit_text("📢 أرسل يوزر القناة (مثال: @MyChannel):")

@router.message(F.text & ~F.text.startswith("/"))
async def handle_channel(m: Message, state: FSMContext):
    s = await state.get_state()
    if s == "waiting_channel":
        data = await state.get_data(); gid = data.get("gid")
        ch = m.text.strip()
        if not ch.startswith("@"): ch = "@" + ch
        store.set_group_setting(gid, "mandatory_channel", ch)
        await m.answer(f"✅ تم تعيين القناة: {ch}")
        await state.clear()

@router.callback_query(F.data == "rm_channel")
async def rm_channel(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    store.set_group_setting(gid, "mandatory_channel", None)
    await c.answer("✅ تم إزالة القناة", show_alert=True)
    await gp_channel(c, state)

@router.callback_query(F.data == "gp_rules")
async def gp_rules(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    if not gid:
        await c.answer("⚠️ اختر مجموعة أولاً!", show_alert=True); return
    g = store.get_group_settings(gid)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="تغيير القوانين", callback_data="chg_rules")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_panel")]
    ])
    await c.message.edit_text(f"📜 قوانين المجموعة:\n\n{g.get('rules', 'لا توجد')}", reply_markup=kb)

@router.callback_query(F.data == "chg_rules")
async def chg_rules(c: CallbackQuery, state: FSMContext):
    await state.set_state("waiting_rules")
    await c.message.edit_text("📜 أرسل القوانين الجديدة:")

@router.message(F.text & ~F.text.startswith("/"))
async def handle_rules(m: Message, state: FSMContext):
    s = await state.get_state()
    if s == "waiting_rules":
        data = await state.get_data(); gid = data.get("gid")
        store.set_group_setting(gid, "rules", m.text)
        await m.answer("✅ تم حفظ القوانين!")
        await state.clear()

@router.callback_query(F.data == "gp_warn")
async def gp_warn(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    if not gid:
        await c.answer("⚠️ اختر مجموعة أولاً!", show_alert=True); return
    txt = ("⚠️ نظام التحذيرات\n\n"
           "• كل تحذير = /warn بالرد على رسالة\n"
           "• إزالة تحذير = /unwarn بالرد\n"
           "• 3 تحذيرات = طرد تلقائي\n\n"
           "📊 استخدم الأوامر في المجموعة مباشرة")
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_panel")]])
    await c.message.edit_text(txt, reply_markup=kb)

@router.callback_query(F.data == "back_panel")
async def back_panel(c: CallbackQuery, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    if gid:
        class FakeMsg:
            def __init__(self): self.answer = c.answer
        await show_group_panel(c.message, gid, state)
    else:
        await main_panel(c)

@router.callback_query(F.data == "back_main")
async def back_main(c: CallbackQuery):
    await c.message.edit_text("🦅 القائمة الرئيسية\n\nاختر:", reply_markup=main_keyboard())

# ===== لوحة المالك =====
@router.callback_query(F.data == "main_owner")
async def main_owner(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID:
        await c.answer("⛔ للمالك فقط!", show_alert=True); return
    groups = store.list_groups()
    tp = len([p for p in premium.values() if p.get("exp", 0) > datetime.now().timestamp()])
    tt = len([t for t in tickets.values() if t.get("status") == "open"])
    txt = (
        f"👑 لوحة المالك\n\n"
        f"📊 الإحصائيات:\n"
        f"👥 مجموعات مسجلة: {len(groups)}\n"
        f"💎 مشتركين بريميوم: {tp}\n"
        f"🎫 تذاكر مفتوحة: {tt}\n"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 بث شامل", callback_data="o_bcast")],
        [InlineKeyboardButton(text="🎫 التذاكر", callback_data="o_tickets")],
        [InlineKeyboardButton(text="💎 البريميوم", callback_data="o_prem")],
        [InlineKeyboardButton(text="👥 المجموعات", callback_data="o_grps")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]
    ])
    await c.message.edit_text(txt, reply_markup=kb)

@router.callback_query(F.data == "o_bcast")
async def o_bcast(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await state.set_state(S.broadcast)
    await c.message.edit_text("📢 أرسل الرسالة للبث الشامل لجميع المجموعات:")

@router.message(S.broadcast)
async def broadcast_msg(m: Message, state: FSMContext):
    sent, fail = 0, 0
    for cid in store.list_groups().keys():
        try:
            await bot.send_message(int(cid), f"📢 {m.text}"); sent += 1
        except: fail += 1
    await m.answer(f"✅ نجح: {sent}\n❌ فشل: {fail}")
    await state.clear()

@router.callback_query(F.data == "o_tickets")
async def o_tickets(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    opens = [(tid, t) for tid, t in tickets.items() if t.get("status") == "open"]
    if not opens:
        txt = "🎧 لا توجد تذاكر مفتوحة."
    else:
        txt = f"🎧 تذاكر مفتوحة ({len(opens)}):\n\n"
        for tid, t in opens[:10]:
            txt += f"🎫 {tid}\n👤 {t.get('user', '?')}\n💬 {t.get('msg', '')[:50]}\n\n"
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="main_owner")]])
    await c.message.edit_text(txt, reply_markup=kb)

@router.callback_query(F.data == "o_prem")
async def o_prem(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    now = datetime.now().timestamp()
    active = {u: d for u, d in premium.items() if d.get("exp", 0) > now}
    txt = f"💎 البريميوم ({len(active)}):\n\n"
    for u, d in list(active.items())[:10]:
        exp = datetime.fromtimestamp(d["exp"]).strftime("%Y-%m-%d")
        txt += f"👤 {u} - {d.get('plan', '?')} - {exp}\n"
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="main_owner")]])
    await c.message.edit_text(txt, reply_markup=kb)

@router.callback_query(F.data == "o_grps")
async def o_grps(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    groups = store.list_groups()
    txt = f"👥 المجموعات ({len(groups)}):\n\n"
    for cid in list(groups.keys())[:15]:
        txt += f"🆔 {cid}\n"
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="main_owner")]])
    await c.message.edit_text(txt, reply_markup=kb)

# ===== الاشتراكات =====
@router.callback_query(F.data == "main_sub")
async def main_sub(c: CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ Basic - 300 نجمة (3 مجموعات)", callback_data="buy_basic")],
        [InlineKeyboardButton(text="⭐⭐ Pro - 800 نجمة (10 مجموعات)", callback_data="buy_pro")],
        [InlineKeyboardButton(text="⭐⭐⭐ Business - 2000 نجمة (لا محدود)", callback_data="buy_biz")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]
    ])
    await c.message.edit_text(
        "💎 خطط البريميوم\n\n"
        "⭐ Basic: 300 نجمة/شهر - 3 مجموعات\n"
        "⭐⭐ Pro: 800 نجمة/شهر - 10 مجموعات + كل الميزات\n"
        "⭐⭐⭐ Business: 2000 نجمة/شهر - لا محدود\n\n"
        "اختر خطة:",
        reply_markup=kb
    )

@router.callback_query(F.data.startswith("buy_"))
async def buy(c: CallbackQuery):
    plan = c.data.split("_")[1]
    prices = {"basic": 300, "pro": 800, "biz": 2000}
    names = {"basic": "Basic", "pro": "Pro", "biz": "Business"}
    await bot.send_invoice(
        chat_id=c.message.chat.id,
        title=f"💎 {names[plan]}",
        description="30 يوم اشتراك في بوت الصقر",
        payload=f"sub_{plan}_{c.from_user.id}",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label="اشتراك", amount=prices[plan])]
    )

@router.message(F.successful_payment)
async def on_pay(m: Message):
    parts = m.successful_payment.invoice_payload.split("_")
    if parts[0] != "sub": return
    plan, uid = parts[1], parts[2]
    exp = datetime.now().timestamp() + 30 * 24 * 3600
    premium[str(uid)] = {"plan": plan, "exp": exp}; save_json("premium.json", premium)
    await m.answer(f"✅ اشتراك {plan}!\nينتهي: {datetime.fromtimestamp(exp).strftime('%Y-%m-%d')}")

# ===== الدعم =====
@router.callback_query(F.data == "main_support")
async def main_support(c: CallbackQuery, state: FSMContext):
    await state.set_state(S.support)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👨‍💻 المطور", url="https://t.me/yemen96")],
        [InlineKeyboardButton(text="📱 واتساب", url=f"https://wa.me/96777680353")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]
    ])
    await c.message.edit_text("🎧 الدعم الفني\n\nأرسل مشكلتك وسيتم الرد عليك.\n\nأو تواصل مباشرة:", reply_markup=kb)

@router.message(S.support)
async def support_msg(m: Message, state: FSMContext):
    tid = f"t_{m.from_user.id}_{int(datetime.now().timestamp())}"
    tickets[tid] = {"user": m.from_user.id, "username": m.from_user.username or "?", "msg": m.text, "status": "open"}
    save_json("tickets.json", tickets)
    try:
        await bot.send_message(ADMIN_ID, f"🎫 تذكرة جديدة!\n👤 {m.from_user.mention} (@{m.from_user.username or '?'})\n💬 {m.text}\n🆔 {tid}")
    except: pass
    await m.answer("✅ تم إرسال تذكرتك. سيتم الرد قريباً.")
    await state.clear()

# ===== أوامر المجموعات (تعمل داخل المجموعة) =====
@router.message(Command("warn"))
async def warn(m: Message):
    if not m.reply_to_message:
        await m.answer("⚠️ رد على رسالة العضو."); return
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem):
        await m.answer("⛔ للمشرفين."); return
    target = m.reply_to_message.from_user
    cnt = store.get_warning_count(m.chat.id, target.id) + 1
    store.set_warning_count(m.chat.id, target.id, cnt)
    store.increment_stat(m.chat.id, "warnings")
    if cnt >= 3:
        try:
            await bot.kick_chat_member(m.chat.id, target.id)
            await bot.unban_chat_member(m.chat.id, target.id)
            store.increment_stat(m.chat.id, "kicks")
        except: pass
        store.set_warning_count(m.chat.id, target.id, 0)
        await m.answer(f"🚫 طُرد {target.mention} بعد {cnt} تحذيرات.")
    else:
        await m.answer(f"⚠️ تحذير {target.mention}\n{cnt}/3")

@router.message(Command("unwarn"))
async def unwarn(m: Message):
    if not m.reply_to_message: return
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem): return
    target = m.reply_to_message.from_user
    cnt = max(0, store.get_warning_count(m.chat.id, target.id) - 1)
    store.set_warning_count(m.chat.id, target.id, cnt)
    await m.answer(f"✅ أزيل تحذير من {target.mention}")

@router.message(Command("mute"))
async def mute(m: Message):
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem):
        await m.answer("⛔ للمشرفين."); return
    if not m.reply_to_message:
        await m.answer("🔇 رد على العضو ثم:\n/mute 60"); return
    parts = m.text.split(); mins = int(parts[1]) if len(parts) > 1 else 60
    target = m.reply_to_message.from_user
    until = datetime.now() + timedelta(minutes=mins)
    try:
        await bot.restrict_chat_member(m.chat.id, target.id, ChatPermissions(can_send_messages=False), until_date=until)
        await m.answer(f"🔇 تم كتم {target.mention} لمدة {mins} دقيقة")
    except Exception as e:
        await m.answer(f"❌ {e}")

@router.message(Command("unmute"))
async def unmute(m: Message):
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem): return
    if not m.reply_to_message: return
    target = m.reply_to_message.from_user
    try:
        await bot.restrict_chat_member(m.chat.id, target.id, ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True, can_add_web_page_previews=True))
        await m.answer(f"✅ تم رفع الكتم عن {target.mention}")
    except: pass

@router.message(Command("ban"))
async def ban(m: Message):
    if not m.reply_to_message: return
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem): return
    target = m.reply_to_message.from_user
    await bot.ban_chat_member(m.chat.id, target.id)
    await m.answer(f"🔒 حُظر {target.mention}")

@router.message(Command("kick"))
async def kick(m: Message):
    if not m.reply_to_message: return
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem): return
    target = m.reply_to_message.from_user
    await bot.kick_chat_member(m.chat.id, target.id)
    await bot.unban_chat_member(m.chat.id, target.id)
    await m.answer(f"🚫 طُرد {target.mention}")

@router.message(Command("pm"))
async def pm(m: Message):
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem):
        await m.answer("⛔ للمشرفين."); return
    if not m.reply_to_message:
        await m.answer("📩 رد على رسالة العضو ثم:\n/pm النص"); return
    parts = m.text.split(maxsplit=1)
    if len(parts) < 2:
        await m.answer("📩 الصيغة: /pm النص"); return
    target = m.reply_to_message.from_user
    try:
        await bot.send_message(target.id, f"📩 رسالة من الإدارة:\n\n{parts[1]}")
        await m.answer(f"✅ تم إرسال رسالة لـ {target.mention}")
    except:
        await m.answer("❌ فشل الإرسال.")

@router.message(Command("setreminder"))
async def setreminder(m: Message):
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem): return
    parts = m.text.split(maxsplit=2)
    if len(parts) < 3:
        await m.answer("⏰ /setreminder 60 النص"); return
    try:
        mins = int(parts[1]); txt = parts[2]
    except:
        await m.answer("⚠️ خطأ."); return
    rid = f"r_{m.chat.id}_{int(datetime.now().timestamp())}"
    reminders[rid] = {"chat_id": m.chat.id, "text": txt, "at": datetime.now().timestamp() + mins * 60}
    save_json("reminders.json", reminders)
    await m.answer(f"✅ تذكير بعد {mins} دقيقة.")
    asyncio.create_task(fire_reminder(rid, mins * 60))

async def fire_reminder(rid, secs):
    await asyncio.sleep(secs)
    if rid in reminders:
        r = reminders.pop(rid); save_json("reminders.json", reminders)
        try:
            await bot.send_message(r["chat_id"], f"⏰ تذكير:\n\n{r['text']}")
        except: pass

@router.message(Command("poll"))
async def poll(m: Message, state: FSMContext):
    mem = await get_mem(m.chat.id, m.from_user.id)
    if not mem or not is_admin(mem):
        await m.answer("⛔ للمشرفين."); return
    await m.answer("📊 أرسل سؤال الاستطلاع:"); await state.set_state(S.poll_q)

@router.message(S.poll_q)
async def poll_q(m: Message, state: FSMContext):
    await state.update_data(q=m.text)
    await m.answer("📝 أرسل الخيارات (كل خيار في سطر):"); await state.set_state(S.poll_o)

@router.message(S.poll_o)
async def poll_o(m: Message, state: FSMContext):
    data = await state.get_data()
    opts = [x.strip() for x in m.text.split("\n") if x.strip()][:10]
    if len(opts) < 2:
        await m.answer("⚠️ تحتاج خيارين."); return
    try:
        await bot.send_poll(m.chat.id, question=data["q"], options=opts)
        await m.answer("✅ تم نشر الاستطلاع!")
    except Exception as e:
        await m.answer(f"❌ {e}")
    await state.clear()

# ===== كابتشا + قناة إجبارية عند الانضمام =====
@router.chat_member()
async def on_join(e: 'ChatMemberUpdated'):
    if not hasattr(e, 'new_chat_member'): return
    cid = e.chat.id; u = e.new_chat_member.user
    if u.is_bot: return
    if e.new_chat_member.status != ChatMemberStatus.MEMBER: return
    g = store.get_group_settings(cid)
    store.increment_stat(cid, "new_members")
    try:
        await bot.restrict_chat_member(cid, u.id, ChatPermissions(can_send_messages=False))
    except: pass
    if g['welcome_enabled']:
        await bot.send_message(cid, f"🦅 أهلاً {u.mention}!\n{g['welcome_message']}")
    buttons = []; text = "🔒 لتفعيل حسابك:\n\n"
    ch = g.get("mandatory_channel")
    if ch:
        text += f"1️⃣ اشترك في: {ch}\n"
        buttons.append([InlineKeyboardButton(text=f"🔗 {ch}", url=f"https://t.me/{ch.replace('@','')}")])
        buttons.append([InlineKeyboardButton(text="✅ تحقق", callback_data=f"chk_{u.id}")])
    if g['captcha_enabled']:
        text += f"2️⃣ اضغط للتأكيد\n"
        buttons.append([InlineKeyboardButton(text=g['captcha_button_text'], callback_data=f"cap_{u.id}")])
    msg = await bot.send_message(cid, text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    store.add_pending_captcha(cid, u.id, datetime.now().timestamp() + g['captcha_timeout_seconds'])
    store.set_captcha_message_id(cid, u.id, msg.message_id)
    asyncio.create_task(kick_later(cid, u.id, msg.message_id, g['captcha_timeout_seconds']))

async def kick_later(cid, uid, mid, t):
    await asyncio.sleep(t)
    pending = store.get_pending_captcha(cid, uid)
    if pending:
        try:
            await bot.kick_chat_member(cid, uid)
            await bot.unban_chat_member(cid, uid)
            await bot.delete_message(cid, mid)
        except: pass
        store.remove_pending_captcha(cid, uid)

async def check_ch(cid, uid):
    g = store.get_group_settings(cid)
    ch = g.get("mandatory_channel")
    if not ch: return True
    try:
        m = await bot.get_chat_member(ch, uid)
        return m.status in [ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]
    except: return False

@router.callback_query(F.data.startswith("cap_"))
async def cap_cb(c: CallbackQuery):
    uid = int(c.data.split("_")[1])
    if c.from_user.id != uid:
        await c.answer("⚠️ ليس لك!", show_alert=True); return
    if not await check_ch(c.message.chat.id, uid):
        g = store.get_group_settings(c.message.chat.id)
        await c.answer(f"⛔ اشترك في {g.get('mandatory_channel')} أولاً!", show_alert=True); return
    try:
        await bot.restrict_chat_member(c.message.chat.id, uid, ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True, can_add_web_page_previews=True))
        await c.message.delete(); await c.answer("✅ تم!", show_alert=True)
        store.remove_pending_captcha(c.message.chat.id, uid)
    except: pass

@router.callback_query(F.data.startswith("chk_"))
async def chk_cb(c: CallbackQuery):
    uid = int(c.data.split("_")[1])
    if c.from_user.id != uid:
        await c.answer("⚠️ ليس لك!", show_alert=True); return
    if await check_ch(c.message.chat.id, uid):
        await c.answer("✅ تم التحقق! اضغط زر الكابتشا.", show_alert=True)
    else:
        await c.answer("⛔ اشترك أولاً!", show_alert=True)

# ===== حذف الروابط تلقائياً =====
@router.message(F.chat.type.in_(["group", "supergroup"]) & F.text)
async def flood_links(m: Message):
    g = store.get_group_settings(m.chat.id)
    store.increment_stat(m.chat.id, "messages")
    mem = await get_mem(m.chat.id, m.from_user.id)
    is_adm = mem and is_admin(mem)
    if not is_adm and g['links_enabled']:
        txt = m.text.lower()
        if any(x in txt for x in ["http://", "https://", "t.me/", "telegram.me/"]):
            try:
                await m.delete(); store.increment_stat(m.chat.id, "links_deleted")
            except: pass
            w = await m.answer(f"⚠️ {m.from_user.mention} الروابط ممنوعة.")
            asyncio.create_task(del_later(w, 10))

async def del_later(m, s):
    await asyncio.sleep(s)
    try: await m.delete()
    except: pass

async def main():
    logging.info("🦅 بدء بوت الصقر...")
    Thread(target=run_flask, daemon=True).start()
    logging.info("🌐 Health OK")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())