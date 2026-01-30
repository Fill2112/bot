# handlers/common/navigation.py
from aiogram import types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession

from states.user_states import OnboardingState
from handlers.keyboards.main_menu import main_menu_kb
from handlers.keyboards.profile import language_inline_kb
from handlers.common.start.service import get_or_create_user

async def nav_start(
    message: types.Message, 
    session: AsyncSession, 
    _: Callable, 
    state: FSMContext, 
    start_args: str | None = None
):
    """
    Универсальная функция перехода в 'Главное меню'.
    Используется и командой /start, и кнопкой 'Назад'.
    """
    # Сбрасываем старые состояния (например, если юзер был в середине процесса смены ника)
    await state.clear()

    # 1. Получаем или создаем юзера
    user, is_new = await get_or_create_user(
        session=session,
        tg_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
        start_args=start_args
    )

    # 2. Логика новичка (или если нет ника)
    if is_new or user.nickname is None:
        # Уведомление рефереру (того, кто пригласил)
        if is_new and user.referrer_id:
            try:
                await message.bot.send_message(
                    chat_id=user.referrer_id,
                    text="🎉 <b>Новый реферал!</b>\nКто-то зарегистрировался по вашей ссылке."
                )
            except Exception:
                pass # Если реферер заблокировал бота, не падаем

        # Отправляем на выбор языка
        await state.set_state(OnboardingState.language)
        
        # Если язык еще не выбран, используем дефолтный (или переданный _)
        await message.answer(
            "👋 Welcome! Please select your language / Пожалуйста, выберите язык:",
            reply_markup=language_inline_kb(_)
        )
    else:
        # 3. Логика старичка -> Главное меню
        await message.answer(
            text=_("start_back", nickname=user.nickname),
            reply_markup=main_menu_kb(_, message.from_user.id) 
        )