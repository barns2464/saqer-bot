import os, json, logging
from datetime import datetime
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage
from flask import Flask
from threading import Thread

# استدعاء اللوحات من الملفات المنفصلة
from admin_panel import router as admin_router
from group_panel import router as group_router

# الإعدادات
logging.basicConfig(level=logging.INFO)
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9190770618:AAG9KxQsmbM2u9iROxStqdpQ8hlhHBg-0EY").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "799886198"))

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

# إعداد البوت
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ربط اللوحات بالبوت
dp.include_router(admin_router)
dp.include_router(group_router)

users_db = load_json("users.json")

@dp.message(CommandStart())
async def start(m: Message):
    uid = str(m.from_user.id)
    if uid not in users_db:
        users_db[uid] = {"name": m.from_user.first_name, "join_date": str(datetime.now())}
        save_json("users.json", users_db)

    # توجيه المستخدم حسب هويته
    if m.from_user.id == ADMIN_ID:
        from admin_panel import owner_keyboard
        txt = "👑 **مرحباً بك أيها المطور**\n\nهذه لوحة التحكم الخاصة بك."
        await m.answer(txt, reply_markup=owner_keyboard(), parse_mode="Markdown")
    else:
        from group_panel import admin_keyboard
        txt = "🦅 **مرحباً بك في بوت الصقر**\n\nهنا يمكنك إدارة مجموعاتك."
        await m.answer(txt, reply_markup=admin_keyboard(), parse_mode="Markdown")

async def main():
    logging.info("🦅 بدء البوت...")
    Thread(target=run_flask, daemon=True).start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
