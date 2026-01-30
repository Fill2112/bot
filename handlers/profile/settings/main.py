# handlers/profile/settings/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession

from handlers.keyboards.profile import settings_kb
from states.user_states import ProfileState
from filters.localized_text import LocalizedText

# --- ИМПОРТЫ ДЛЯ НАВИГАЦИИ ---
from handlers.common.back import back_registry
from handlers.profile.main import show_profile
# -----------------------------

router = Router()

@router.message(LocalizedText("btn_settings"))
async def show_settings(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    await state.set_state(ProfileState.settings)
    await message.answer(
        text=_("settings_title"),
        reply_markup=settings_kb(_)
    )

# === РЕГИСТРАЦИЯ ВОЗВРАТА ===
# Из Настроек возвращаемся в Профиль
back_registry.register(ProfileState.settings, show_profile)