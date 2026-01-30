# handlers/profile/referral/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import User
from handlers.keyboards.profile import referral_kb
from states.user_states import ProfileState
from filters.localized_text import LocalizedText

# --- ИМПОРТЫ ДЛЯ НАВИГАЦИИ ---
from handlers.common.back import back_registry
from handlers.profile.main import show_profile
# -----------------------------

router = Router()

@router.message(LocalizedText("btn_referral"))
async def show_referral(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    await state.set_state(ProfileState.referral)
    
    stmt = select(User).where(User.tg_id == message.from_user.id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    count = user.referrals_count
    if count < 10:
        rank = "Standard (10%)"
    elif count < 50:
        rank = "Pro (15%)"
    else:
        rank = "Shadow (20%)"
        
    bot_info = await message.bot.get_me()
    bot_username = bot_info.username
    
    ref_link = f"https://t.me/{bot_username}?start={user.tg_id}"
    
    text = _("referral_stats_title", 
             count=count,
             total=f"{user.referral_total_earned:.2f}",
             balance=f"{user.referral_balance:.2f}",
             rank=rank,
             link=ref_link
    )
    
    await message.answer(
        text=text,
        reply_markup=referral_kb(_)
    )

# === РЕГИСТРАЦИЯ ВОЗВРАТА ===
back_registry.register(ProfileState.referral, show_profile)