import os, json
from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, Message
from aiogram.enums import ChatMemberStatus
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from group_store import GroupStore
from pathlib import Path

router = Router()
store = GroupStore(Path("groups.json"))

class GroupStates(StatesGroup):
    set_rules = State()

def admin_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🦅 إدارة مجموعاتي", callback_data="list_groups")],
        [InlineKeyboardButton(text="🎧 الدعم الفني", url="https://t.me/yemen96")]
    ])

@router.callback_query(F.data == "admin_main")
async def admin_main(c: CallbackQuery):
    txt = (
        "🦅 **لوحة تحكم المشرف**\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "مرحباً بك. من هنا يمكنك إدارة مجموعاتك والتحكم بكل إعداداتها.\n\n"
        "👇 *اختر مجموعتك:*"
    )
    await c.message.edit_text(txt, reply_markup=admin_keyboard(), parse_mode="Markdown")

@router.callback_query(F.data == "list_groups")
async def list_groups(c: CallbackQuery):
    groups = store.list_groups()
    kb = []
    for gid in groups.keys():
        kb.append([InlineKeyboardButton(text=f"👥 إدارة المجموعة {gid}", callback_data=f"mng_{gid}")])
    kb.append([InlineKeyboardButton(text="🔙 رجوع", callback_data="admin_main")])
    
    if len(kb) == 1:
        await c.message.edit_text("⚠️ لا توجد مجموعات مسجلة.", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 رجوع", callback_data="admin_main")]]))
    else:
        await c.message.edit_text("🦅 اختر المجموعة:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@router.callback_query(F.data.startswith("mng_"))
async def manage_group(c: CallbackQuery):
    gid = int(c.data.split("_")[1])
    g = store.get_group_settings(gid)
    
    txt = (
        f"🦅 **إدارة المجموعة**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🆔 **المعرف:** `{gid}`\n\n"
        f"⚙️ **الإعدادات:**\n"
        f"👋 الترحيب: {'✅' if g['welcome_enabled'] else '❌'}\n"
        f"🔗 حذف الروابط: {'✅' if g['links_enabled'] else '❌'}\n"
        f"📜 القوانين: {'✅' if g.get('rules') else '❌'}\n"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👋 الترحيب", callback_data=f"tog_welcome_{gid}"),
         InlineKeyboardButton(text="🔗 الروابط", callback_data=f"tog_links_{gid}")],
        [InlineKeyboardButton(text="📜 القوانين", callback_data=f"set_rules_{gid}")],
        [InlineKeyboardButton(text="🔙 رجوع", callback_data="list_groups")]
    ])
    await c.message.edit_text(txt, reply_markup=kb, parse_mode="Markdown")

@router.callback_query(F.data.startswith("tog_welcome_"))
async def tog_welcome(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "welcome_enabled", not g['welcome_enabled'])
    await c.answer("✅ تم التغيير"); await manage_group(c)

@router.callback_query(F.data.startswith("tog_links_"))
async def tog_links(c: CallbackQuery):
    gid = int(c.data.split("_")[2])
    g = store.get_group_settings(gid)
    store.set_group_setting(gid, "links_enabled", not g['links_enabled'])
    await c.answer("✅ تم التغيير"); await manage_group(c)

@router.callback_query(F.data.startswith("set_rules_"))
async def set_rules_prompt(c: CallbackQuery, state: FSMContext):
    gid = int(c.data.split("_")[2])
    await state.update_data(gid=gid); await state.set_state(GroupStates.set_rules)
    await c.message.edit_text("📜 أرسل القوانين الجديدة:")

@router.message(GroupStates.set_rules)
async def save_rules(m: Message, state: FSMContext):
    data = await state.get_data(); gid = data.get("gid")
    store.set_group_setting(gid, "rules", m.text)
    await m.answer("✅ تم حفظ القوانين!"); await state.clear()
