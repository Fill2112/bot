# handlers/trading/demo/connect.py
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession

from states.user_states import TradingState
from filters.localized_text import LocalizedText
from services.capital import capital_client
from database.repo.accounts import AccountRepo
from handlers.keyboards.common import common_back_kb

router = Router()

# 1. Старт подключения
@router.message(LocalizedText("btn_demo_connect"))
async def start_connect(message: types.Message, _: Callable, state: FSMContext):
    await state.set_state(TradingState.demo_connect_login)
    await message.answer(
        _("demo_connect_ask_login"),
        reply_markup=common_back_kb(_)
    )

# 2. Получили Логин -> Просим Пароль
@router.message(TradingState.demo_connect_login)
async def process_login(message: types.Message, _: Callable, state: FSMContext):
    await state.update_data(login=message.text.strip())
    await state.set_state(TradingState.demo_connect_password)
    await message.answer(_("demo_connect_ask_password"), reply_markup=common_back_kb(_))

# 3. Получили Пароль -> Просим API Key
@router.message(TradingState.demo_connect_password)
async def process_password(message: types.Message, _: Callable, state: FSMContext):
    await state.update_data(password=message.text.strip())
    await state.set_state(TradingState.demo_connect_key)
    
    # Удаляем сообщение с паролем для безопасности
    try:
        await message.delete()
    except:
        pass
        
    await message.answer(_("demo_connect_ask_key"), reply_markup=common_back_kb(_))

# 4. Получили API Key -> Проверяем и Сохраняем
@router.message(TradingState.demo_connect_key)
async def process_key(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    api_key = message.text.strip()
    
    try:
        await message.delete()
    except:
        pass

    data = await state.get_data()
    login = data.get("login")
    password = data.get("password")

    msg = await message.answer("⏳ " + _("demo_connecting_wait"))

    # Проверяем коннект через сервис (теперь возвращает кортеж)
    account_info, error_msg = await capital_client.check_connection(login, password, api_key)

    if error_msg or not account_info:
        error_text = error_msg if error_msg else _("demo_connect_fail")
        await msg.edit_text(f"❌ {error_text}")
        return

    # Если успех - сохраняем в БД
    repo = AccountRepo(session)
    
    # ИСПРАВЛЕНО: Передаем login как account_name
    await repo.add_account(
        user_id=message.from_user.id, 
        api_key=api_key, 
        password=password,
        account_name=login 
    )
    
    await msg.edit_text("✅ " + _("demo_connect_success"))
    
    # Очищаем стейт
    await state.clear()
    
    # Перенаправляем пользователя обратно в Демо меню
    # Lazy import, чтобы избежать циклической зависимости
    from handlers.trading.demo.main import show_demo_mode
    await show_demo_mode(message, session, _, state)