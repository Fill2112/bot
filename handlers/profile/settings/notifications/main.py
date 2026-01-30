# handlers/profile/settings/notifications/main.py
from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import User
from database.repo.users import UserRepo
from states.user_states import ProfileState
from filters.localized_text import LocalizedText
from handlers.keyboards.profile import notifications_kb
from handlers.keyboards.common import common_back_kb

# --- ИМПОРТЫ ДЛЯ НАВИГАЦИИ ---
from handlers.common.back import back_registry
from handlers.profile.settings.main import show_settings
# -----------------------------

router = Router()

@router.message(LocalizedText("btn_notifications"))
async def show_notifications(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    await state.set_state(ProfileState.settings_notifications)
    
    stmt = select(User).where(User.tg_id == message.from_user.id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    status_text = _("notif_on") if user.notifications_enabled else _("notif_off")
    
    # Отправляем клавиатуру "Назад" отдельным сообщением или прикрепляем к тексту
    # В данном случае, так как у тебя inline кнопки переключателя, "Назад" идет Reply кнопкой снизу
    await message.answer("👇", reply_markup=common_back_kb(_))
    
    await message.answer(
        _("notif_title", status=status_text),
        reply_markup=notifications_kb(_, user.notifications_enabled)
    )

@router.callback_query(F.data == "notif_disable")
async def disable_notif(callback: types.CallbackQuery, session: AsyncSession, _: Callable):
    repo = UserRepo(session)
    await repo.toggle_notifications(callback.from_user.id, False)
    
    status_text = _("notif_off")
    await callback.message.edit_text(
        _("notif_title", status=status_text),
        reply_markup=notifications_kb(_, False)
    )
    await callback.answer(_("notif_off"))

@router.callback_query(F.data == "notif_enable")
async def enable_notif(callback: types.CallbackQuery, session: AsyncSession, _: Callable):
    repo = UserRepo(session)
    await repo.toggle_notifications(callback.from_user.id, True)
    
    status_text = _("notif_on")
    await callback.message.edit_text(
        _("notif_title", status=status_text),
        reply_markup=notifications_kb(_, True)
    )
    await callback.answer(_("notif_on"))

# === РЕГИСТРАЦИЯ ВОЗВРАТА ===
back_registry.register(ProfileState.settings_notifications, show_settings)