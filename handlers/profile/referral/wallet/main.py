# handlers/profile/referral/wallet/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import User
from filters.localized_text import LocalizedText
from states.user_states import ProfileState
from handlers.keyboards.common import common_back_kb

# --- ДОБАВЛЯЕМ ---
from handlers.common.back import back_registry
from handlers.profile.referral.main import show_referral
# -----------------

router = Router()

@router.message(LocalizedText("btn_wallet"))
async def show_wallet(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    await state.set_state(ProfileState.referral_wallet)
    
    stmt = select(User).where(User.tg_id == message.from_user.id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    await message.answer(
        _("wallet_info", balance=f"{user.referral_balance:.2f}"),
        reply_markup=common_back_kb(_)
    )

# === РЕГИСТРАЦИЯ ===
back_registry.register(ProfileState.referral_wallet, show_referral)