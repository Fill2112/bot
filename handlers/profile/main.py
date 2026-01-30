# handlers/profile/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import User
from handlers.keyboards.profile import profile_kb
from states.user_states import ProfileState
from filters.localized_text import LocalizedText

from handlers.common.back import back_registry
# ИЗМЕНЕНИЕ: Импортируем nav_start
from handlers.common.navigation import nav_start

router = Router()

@router.message(LocalizedText("btn_profile")) 
async def show_profile(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    await state.set_state(ProfileState.main)

    stmt = select(User).where(User.tg_id == message.from_user.id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        nickname = "Unknown"
        username = "Unknown"
        reg_date = "N/A"
    else:
        nickname = user.nickname or _('no_username')
        username = f"@{user.username}" if user.username else _('no_username')
        reg_date = user.created_at.strftime('%Y-%m-%d')

    text = (
        f"{_('profile_title')}\n\n"
        f"╔ <b>{_('label_id')}</b> <code>{message.from_user.id}</code>\n"
        f"╠ <b>{_('label_nik')}</b> <code>#{nickname}</code>\n"
        f"╠ <b>{_('label_username')}</b> <code>{username}</code>\n"
        f"╚ <b>{_('label_reg')}</b> <code>{reg_date}</code>"
    )

    await message.answer(text=text, reply_markup=profile_kb(_))

# ИЗМЕНЕНИЕ: Регистрируем nav_start вместо cmd_start
back_registry.register(ProfileState.main, nav_start)