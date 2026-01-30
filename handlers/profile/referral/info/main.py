# handlers/profile/referral/info/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable

from filters.localized_text import LocalizedText
from states.user_states import ProfileState
from handlers.keyboards.common import common_back_kb

# --- ДОБАВЛЯЕМ ---
from handlers.common.back import back_registry
from handlers.profile.referral.main import show_referral
# -----------------

router = Router()

@router.message(LocalizedText("btn_conditions_faq"))
async def show_conditions(message: types.Message, _: Callable, state: FSMContext):
    await state.set_state(ProfileState.referral_info)
    
    await message.answer(
        _("conditions_faq_text"),
        reply_markup=common_back_kb(_)
    )

# === РЕГИСТРАЦИЯ ===
back_registry.register(ProfileState.referral_info, show_referral)