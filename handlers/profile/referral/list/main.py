# handlers/profile/referral/list/main.py
import math
from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import User
from filters.localized_text import LocalizedText
from states.user_states import ProfileState
from handlers.keyboards.common import common_back_kb
from handlers.keyboards.profile import referral_pagination_kb

# --- ДОБАВЛЯЕМ ---
from handlers.common.back import back_registry
from handlers.profile.referral.main import show_referral
# -----------------

router = Router()
ITEMS_PER_PAGE = 9

@router.message(LocalizedText("btn_ref_list"))
async def show_referral_list(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    await state.set_state(ProfileState.referral_list)
    await message.answer(_("ref_list_header_msg"), reply_markup=common_back_kb(_))
    await show_page(session, message, 0, _, is_edit=False)

# ... (Остальной код хендлеров пагинации и поиска оставляем как был) ...

@router.callback_query(F.data.startswith("ref_page_"))
async def change_page(callback: types.CallbackQuery, session: AsyncSession, _: Callable):
    page = int(callback.data.split("_")[2])
    await show_page(session, callback.message, page, _, is_edit=True)
    await callback.answer()

@router.callback_query(F.data == "ignore")
async def ignore_click(callback: types.CallbackQuery):
    await callback.answer()

@router.callback_query(F.data.startswith("ref_show_"))
async def show_ref_info(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    tg_id = parts[2]
    date = parts[3]
    text = f"👤 ID: {tg_id}\n📅 Join: {date}"
    await callback.answer(text, show_alert=True)

@router.callback_query(F.data == "ref_search")
async def start_search(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(ProfileState.referral_search)
    await callback.answer()
    await callback.message.answer("🔍 Введите ID или Ник реферала:")

@router.message(ProfileState.referral_search)
async def process_search(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    # ... (логика поиска) ...
    query = message.text.strip().replace("#", "") 
    if query.isdigit():
        stmt = select(User).where((User.referrer_id == message.from_user.id) & (User.tg_id == int(query)))
    else:
        stmt = select(User).where((User.referrer_id == message.from_user.id) & (User.nickname == query))
    
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user:
        nick = user.nickname or "NoNick"
        date = user.created_at.strftime('%Y-%m-%d')
        text = f"✅ Найдено:\n👤 #{nick}\n🆔 {user.tg_id}\n📅 {date}"
    else:
        text = "❌ Реферал не найден."
        
    await state.set_state(ProfileState.referral_list)
    await message.answer(text, reply_markup=common_back_kb(_))

async def show_page(session: AsyncSession, message: types.Message, page: int, _: Callable, is_edit: bool = False):
    # ... (логика страниц) ...
    chat_id = message.chat.id
    stmt = select(User).where(User.referrer_id == chat_id).order_by(User.created_at.desc())
    result = await session.execute(stmt)
    all_refs = result.scalars().all()
    
    total_items = len(all_refs)
    if total_items == 0: total_pages = 1
    else: total_pages = math.ceil(total_items / ITEMS_PER_PAGE)
    
    start = page * ITEMS_PER_PAGE
    end = start + ITEMS_PER_PAGE
    current_refs = all_refs[start:end]
    
    refs_data = []
    for r in current_refs:
        refs_data.append({'id': r.tg_id, 'nick': r.nickname, 'date': r.created_at.strftime('%Y-%m-%d')})
        
    kb = referral_pagination_kb(refs_data, page, total_pages, _)
    text = f"📋 <b>{_('ref_list_title')}</b>\nВсего: {total_items} | Страница: {page+1}/{total_pages}"
    
    if is_edit: await message.edit_text(text, reply_markup=kb)
    else: await message.answer(text, reply_markup=kb)

# === РЕГИСТРАЦИЯ ===
# И список, и поиск возвращают в меню рефералов
back_registry.register(ProfileState.referral_list, show_referral)
back_registry.register(ProfileState.referral_search, show_referral)