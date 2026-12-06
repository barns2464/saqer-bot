import os, json, logging, asyncio
from datetime import datetime
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.fsm.storage.memory import MemoryStorage
from flask import Flask
from threading import Thread

# استدعاء اللوحات المنفصلة
from admin_panel import router as admin_router, owner_keyboard
from group_panel import router as group_router, admin_keyboard

logging.basicConfig(level=logging.INFO)

# قراءة التوكن من Railway بأمان (لم نعد نكتبه في الكود)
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

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ربط الملفات بالبوت
dp.include_router(admin_router)
dp.include_router(group_router)

@dp.message(CommandStart())
async def start(m: Message):
    # 🛑 إصلاح المشكلة: منع عمل لوحة التحكم في المجموعات
    if m.chat.type != "private":
        await m.answer("عذراً، لوحة التحكم تعمل فقط في الخاص. يرجى مراسلة البوت هنا للتحكم: @SaqerAdminBot")
        return

    # حفظ المستخدم في ملف JSON لضمان عمل الإحصائيات
    users = load_json("users.json")
    uid = str(m.from_user.id)
    if uid not in users:
        users[uid] = {"name": m.from_user.first_name, "join_date": str(datetime.now())}
        save_json("users.json", users)

    # توجيه المستخدم حسب رتبته (خاص)
    if m.from_user.id == ADMIN_ID:
        txt = "👑 **مرحباً بك أيها المطور**\n\nهذه لوحة التحكم الخاصة بك للسيطرة على البوت بالكامل."
        await m.answer(txt, reply_markup=owner_keyboard(), parse_mode="Markdown")
    else:
        txt = "🦅 **مرحباً بك في بوت الصقر**\n\nهنا يمكنك إدارة مجموعاتك والتحكم بكل إعداداتها."
        await m.answer(txt, reply_markup=admin_keyboard(), parse_mode="Markdown")

async def main():
    logging.info("🦅 بدء البوت...")
    Thread(target=run_flask, daemon=True).start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
