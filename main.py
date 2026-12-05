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
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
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
users_db = load_json("users.json")
groups_premium = load_json("groups_premium.json") # حفظ اشتراكات المجموعات

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)

class S(StatesGroup):
    ads_content = State()
    support = State()
    set_rules = State()
    payment_proof = State()

def is_admin(m):
    return m.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]

async def get_mem(cid, uid):
    try: return await bot.get_chat_member(cid, uid)
    except: return None

# ===== التحقق من حالة الاشتراك =====
def get_group_sub(gid):
    gid = str(gid)
    if gid not in groups_premium:
        # تفعيل التجربة المجانية 3 أيام لأول مرة
        groups_premium[gid] = {
            "type": "trial",
            "expire": (datetime.now() + timedelta(days=3)).timestamp()
        }
        save_json("groups_premium.json", groups_premium)
    return groups_premium[gid]

def is_premium(gid):
    sub = get_group_sub(gid)
    return datetime.now().timestamp() < sub["expire"]

# ===== القائمة الرئيسية =====
def main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🦅 لوحة تحكم المجموعات", callback_data="panel_groups"),
         InlineKeyboardButton(text="📢 الإعلانات", callback_data="panel_ads")],
        [InlineKeyboardButton(text="📊 الإحصائيات", callback_data="panel_stats"),
         InlineKeyboardButton(text="🛡️ الحماية والقوانين", callback_data="panel_protection")],
        [InlineKeyboardButton(text="🕋 مواقيت الصلاة", callback_data="panel_prayer"),
         InlineKeyboardButton(text="🎮 الألعاب", callback_data="panel_games")],
        [InlineKeyboardButton(text="👨‍💻 المطور", url="https://t.me/yemen96")]
    ])

@router.message(CommandStart())
async def start(m: Message):
    txt = f"🦅 أهلاً بك {m.from_user.first_name}!\n\nاختر القسم أدناه:"
    await m.answer(txt, reply_markup=main_keyboard())

@router.callback_query(F.data == "back_main")
async def back_main(c: CallbackQuery):
    await c.message.edit_text("🦅 القائمة الرئيسية:", reply_markup=main_keyboard())

# ===== لوحة تحكم المجموعات =====
@router.callback_query(F.data == "panel_groups")
async def groups_panel(c: CallbackQuery):
    groups = store.list_groups()
    if not groups:
        await c.message.edit_text("⚠️ أضف البوت لمجموعتك أولاً!", 
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))
        return

    kb = []
    for gid in groups.keys():
        kb.append([InlineKeyboardButton(text=f"👥 مجموعة {gid}", callback_data=f"mng_{gid}")])
    kb.append([InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")])
    await c.message.edit_text("🦅 اختر المجموعة:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@router.callback_query(F.data.startswith("mng_"))
async def manage_group(c: CallbackQuery):
    gid = int(c.data.split("_")[1])
    
    # التحقق من أن المستخدم مشرف في هذه المجموعة
    mem = await get_mem(gid, c.from_user.id)
    if not mem or not is_admin(mem):
        await c.answer("⛔ عذراً، أنت لست مشرفاً في هذه المجموعة!", show_alert=True)
        return

    g = store.get_group_settings(gid)
    sub = get_group_sub(gid)
    is_prem = is_premium(gid)
    
    status = "💎 مدفوع (Premium)" if sub["type"] == "premium" else "⏳ تجريبي"
    if not is_prem: status = "🔴 منتهي"

    txt = (
        f"🦅 **إدارة المجموعة {gid}**\n"
        f"👤 المشرف: {c.from_user.first_name}\n\n"
        f"💳 **حالة الاشتراك:** {status}\n"
        f"📅 ينتهي في: {datetime.fromtimestamp(sub['expire']).strftime('%Y-%m-%d')}\n\n"
        f"⚙️ **الإعدادات:**\n"
        f"👋 ترحيب: {'✅' if g['welcome_enabled'] else '❌'}\n"
        f"🔗 روابط: {'✅' if g['links_enabled'] else '❌'}\n"
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 ترقية الاشتراك", callback_data=f"upg_{gid}")],
        [InlineKeyboardButton(text="👋 الترحيب", callback_data=f"tog_welcome_{gid}"),
         InlineKeyboardButton(text="🔗 الروابط", callback_data=f"tog_links_{gid}")],
        [InlineKeyboardButton(text="📜 القوانين", callback_data=f"set_rules_{gid}"),
         InlineKeyboardButton(text="🔙 رجوع", callback_data="panel_groups")]
    ])
    await c.message.edit_text(txt, reply_markup=kb, parse_mode="Markdown")

# ===== ترقية الاشتراك (نظام الدفع) =====
@router.callback_query(F.data.startswith("upg_"))
async def upgrade(c: CallbackQuery):
    gid = int(c.data.split("_")[1])
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ نجوم تيليجرام", callback_data=f"pay_tg_{gid}")],
        [InlineKeyboardButton(text="💵 محافظ إلكترونية", callback_data=f"pay_ew_{gid}")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data=f"mng_{gid}")]
    ])
    await c.message.edit_text("💳 **اختر طريقة الدفع**\n\n• الاشتراك الشهري: 500 نجمة (أو 5$)\n• يفتح جميع الميزات (حماية متقدمة، إعلانات، ألعاب، إلخ)", reply_markup=kb)

@router.callback_query(F.data.startswith("pay_tg_"))
async def pay_tg(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    await bot.send_invoice(
        chat_id=c.message.chat.id,
        title=f"اشتراك شهر - مجموعة {gid}",
        description="ترقية المجموعة لباقة Premium لمدة 30 يوماً",
        payload=f"prem_group_{gid}",
        provider_token="", # اتركه فارغاً لاستخدام نجوم تيليجرام
        currency="XTR",
        prices=[LabeledPrice(label="اشتراك", amount=500)]
    )

@router.message(F.successful_payment)
async def on_pay(m: Message):
    parts = m.successful_payment.invoice_payload.split("_")
    if parts[0] == "prem" and parts[1] == "group":
        gid = parts[2]
        groups_premium[gid] = {"type": "premium", "expire": (datetime.now() + timedelta(days=30)).timestamp()}
        save_json("groups_premium.json", groups_premium)
        await m.answer(f"🎉 **تم ترقية المجموعة {gid} بنجاح!**\n\nاستمتع بجميع الميزات.")

@router.callback_query(F.data.startswith("pay_ew_"))
async def pay_ew(c: CallbackQuery, state: FSMContext):
    gid = int(c.data.split("_")[2])
    await state.update_data(gid=gid)
    await state.set_state(S.payment_proof)
    
    txt = (
        "💵 **الدفع عبر المحافظ الإلكترونية**\n\n"
        "يرجى تحويل 5$ إلى أحد الحسابات التالية:\n\n"
        "📱 **جيب (Jaib):** 777123456\n"
        "📱 **الكريمي (Alkuraimi):** 123456789\n"
        "📱 **سوي (Swi):** 777123456\n\n"
        "بعد التحويل، **أرسل صورة الإيصال هنا**، وسيتم تفعيل الاشتراك خلال دقائق."
    )
    await c.message.edit_text(txt, parse_mode="Markdown")

@router.message(S.payment_proof, F.photo)
async def receive_proof(m: Message, state: FSMContext):
    data = await state.get_data()
    gid = data.get("gid")
    await state.clear()
    
    # إرسال الإيصال للمطور
    try:
        await bot.send_photo(ADMIN_ID, m.photo[-1].file_id, 
            caption=f"💵 إيصال جديد لترقية مجموعة!\n🆔 المجموعة: {gid}\n👤 المشرف: {m.from_user.first_name}")
        await m.answer("✅ تم استلام الإيصال! سيتم تفعيل الاشتراك خلال دقائق.")
    except:
        await m.answer("❌ حدث خطأ، تواصل مع المطور مباشرة.")

# ===== الميزات (محمية بالاشتراك) =====
@router.callback_query(F.data.startswith("tog_welcome_"))
async def tog_welcome(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    if not is_premium(gid):
        await c.answer("⛔ هذه الميزة متاحة فقط للباقة المدفوعة! يرجى الترقية.", show_alert=True)
        return
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "welcome_enabled", not g['welcome_enabled'])
    await c.answer("✅ تم التغيير")
    await manage_group(c)

@router.callback_query(F.data.startswith("tog_links_"))
async def tog_links(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    if not is_premium(gid):
        await c.answer("⛔ هذه الميزة متاحة فقط للباقة المدفوعة! يرجى الترقية.", show_alert=True)
        return
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "links_enabled", not g['links_enabled'])
    await c.answer("✅ تم التغيير")
    await manage_group(c)

# ===== إدارة ميزات المجموعة =====
@router.callback_query(F.data.startswith("set_rules_"))
async def set_rules_prompt(c: CallbackQuery, state: FSMContext):
    gid = int(c.data.split("_")[2])
    if not is_premium(gid):
        await c.answer("⛔ للمشتركين فقط!", show_alert=True); return
    await state.update_data(gid=gid)
    await state.set_state(S.set_rules)
    await c.message.edit_text("📜 أرسل القوانين الجديدة:")

@router.message(S.set_rules)
async def save_rules(m: Message, state: FSMContext):
    data = await state.get_data()
    gid = data.get("gid")
    store.set_group_setting(gid, "rules", m.text)
    await m.answer("✅ تم حفظ القوانين!")
    await state.clear()

# ===== أقسام أخرى (قيد التطوير) =====
@router.callback_query(F.data.in_(["panel_ads", "panel_stats", "panel_protection", "panel_prayer", "panel_games"]))
async def other_sections(c: CallbackQuery):
    await c.message.edit_text("🚧 هذا القسم قيد التطوير، وسيتم إضافته قريباً جداً!", 
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="back_main")]]))

# ===== تشغيل البوت =====
async def main():
    logging.info("🦅 بدء بوت الصقر...")
    Thread(target=run_flask, daemon=True).start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
