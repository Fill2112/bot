# handlers/profile/settings/nickname/main.py
import re
from datetime import datetime
from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import User
from database.repo.users import UserRepo
from states.user_states import ProfileState
from handlers.keyboards.profile import confirm_nick_kb, settings_kb, change_nick_start_kb
from filters.localized_text import LocalizedText

# --- ДОБАВЛЯЕМ ---
from handlers.common.back import back_registry
from handlers.profile.settings.main import show_settings
# -----------------

router = Router()
NICK_REGEX = re.compile(r'^[a-zA-Z0-9_]{3,10}$')

@router.message(LocalizedText("btn_change_nick"))
async def show_nick_info(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    stmt = select(User).where(User.tg_id == message.from_user.id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user.nickname_updated_at:
        date_str = user.nickname_updated_at.strftime('%d.%m.%Y')
    else:
        date_str = user.created_at.strftime('%d.%m.%Y')

    await message.answer(
        text=_("nick_info_title", nickname=user.nickname, date=date_str),
        reply_markup=change_nick_start_kb(_)
    )

@router.callback_query(F.data == "start_change_nick")
async def start_change_nick(callback: types.CallbackQuery, session: AsyncSession, _: Callable, state: FSMContext):
    repo = UserRepo(session)
    user = await repo.get_user(callback.from_user.id)
    
    # ... (проверка 31 дня опущена для краткости, она такая же) ...
    if user.nickname_updated_at:
        last_update = user.nickname_updated_at.replace(tzinfo=None)
        now = datetime.now()
        delta = now - last_update
        if delta.days < 31:
            days_left = 31 - delta.days
            await callback.answer(_("nick_cooldown_error", days=days_left), show_alert=True)
            return

    await state.set_state(ProfileState.nick_change_input)
    await callback.message.edit_text(_("nick_change_ask"))

@router.message(ProfileState.nick_change_input)
async def process_new_nick(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    nickname = message.text.strip()
    if not NICK_REGEX.match(nickname):
        await message.answer(_("nick_invalid_format"))
        return

    stmt = select(User).where(User.nickname == nickname)
    result = await session.execute(stmt)
    is_taken = result.scalar_one_or_none()
    
    if is_taken:
        await message.answer(_("nick_taken", nickname=nickname))
        return
        
    await state.update_data(new_nick=nickname)
    await state.set_state(ProfileState.nick_change_confirm)
    
    await message.answer(
        text=_("nick_change_confirm", nickname=nickname),
        reply_markup=confirm_nick_kb(_)
    )

# ... (Остальные хендлеры подтверждения и отмены оставляем) ...
@router.callback_query(F.data == "confirm_new_nick")
async def confirm_change(callback: types.CallbackQuery, session: AsyncSession, _: Callable, state: FSMContext):
    data = await state.get_data()
    new_nick = data.get("new_nick")
    repo = UserRepo(session)
    await repo.update_nickname(callback.from_user.id, new_nick)
    await callback.message.delete()
    await state.set_state(ProfileState.settings)
    await callback.message.answer(text=_("nick_change_success", nickname=new_nick), reply_markup=settings_kb(_))

@router.callback_query(F.data == "cancel_change_nick")
async def cancel_change(callback: types.CallbackQuery, _: Callable, state: FSMContext):
    await callback.message.delete()
    await state.set_state(ProfileState.settings)
    await callback.message.answer(_("settings_title"), reply_markup=settings_kb(_))

# === РЕГИСТРАЦИЯ ===
# Если мы вводим ник или подтверждаем его -> Назад (или отмена) должна кидать в Настройки
back_registry.register(ProfileState.nick_change_input, show_settings)
back_registry.register(ProfileState.nick_change_confirm, show_settings)