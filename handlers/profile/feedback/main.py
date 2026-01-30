# handlers/profile/feedback/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable

from filters.localized_text import LocalizedText
from states.user_states import ProfileState
from handlers.keyboards.profile import feedback_kb

# --- ИМПОРТЫ ДЛЯ НАВИГАЦИИ ---
from handlers.common.back import back_registry
from handlers.profile.main import show_profile
# -----------------------------

router = Router()

@router.message(LocalizedText("btn_feedback"))
async def show_feedback(message: types.Message, _: Callable, state: FSMContext):
    await state.set_state(ProfileState.feedback)
    
    await message.answer(
        text=_("feedback_in_dev"),
        reply_markup=feedback_kb(_)
    )

# === РЕГИСТРАЦИЯ ВОЗВРАТА ===
back_registry.register(ProfileState.feedback, show_profile)