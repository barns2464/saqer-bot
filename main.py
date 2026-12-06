"""
Saqer Bot Main File
Developed by Abu Waad - Haitham Saleh Sarhan
"""

import asyncio
import logging

from threading import Thread
from flask import Flask

from aiogram import Bot
from aiogram import Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message

from settings import (
    BOT_TOKEN,
    ADMIN_ID,
    BOT_NAME
)

from database import initialize_database

from security import (
    is_banned
)

from admin_panel import (
    router as admin_router,
    owner_keyboard
)

from group_panel import (
    router as group_router,
    admin_keyboard
)

# ==========================================
# Logging
# ==========================================

logging.basicConfig(
    level=logging.INFO
)

# ==========================================
# Flask Health Check
# ==========================================

app = Flask(__name__)

@app.route("/health")
def health():
    return {
        "status": "ok",
        "bot": BOT_NAME
    }

def run_flask():
    app.run(
        host="0.0.0.0",
        port=8080
    )

# ==========================================
# Bot
# ==========================================

bot = Bot(
    token=BOT_TOKEN
)

dp = Dispatcher()

# ==========================================
# Routers
# ==========================================

dp.include_router(
    admin_router
)

dp.include_router(
    group_router
)

# ==========================================
# Start Command
# ==========================================

@dp.message(CommandStart())
async def start_command(
    message: Message
):

    if is_banned(
        message.from_user.id
    ):

        await message.answer(
            "🚫 تم حظر حسابك من استخدام البوت."
        )

        return

    # المطور

    if message.from_user.id == ADMIN_ID:

        await message.answer(
            "👑 مرحباً بك في لوحة المطور",
            reply_markup=owner_keyboard()
        )

        return

    # المستخدم العادي

    await message.answer(
        "🦅 مرحباً بك في بوت صقر",
        reply_markup=admin_keyboard()
    )

# ==========================================
# Startup
# ==========================================

async def on_startup():

    initialize_database()

    logging.info(
        "✅ Database initialized"
    )

    logging.info(
        "🦅 Saqer Bot Started"
    )

# ==========================================
# Main
# ==========================================

async def main():

    await on_startup()

    Thread(
        target=run_flask,
        daemon=True
    ).start()

    await dp.start_polling(
        bot
    )

# ==========================================
# Run
# ==========================================

if __name__ == "__main__":

    asyncio.run(
        main()
    )
