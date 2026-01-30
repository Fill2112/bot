# handlers/trading/demo/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from handlers.keyboards.trading import trading_demo_connect_kb, trading_demo_kb
from states.user_states import TradingState
from filters.localized_text import LocalizedText
from database.repo.accounts import AccountRepo
from services.capital import capital_client
from database.models import BrokerAccount

# --- ИМПОРТЫ ДЛЯ НАВИГАЦИИ ---
from handlers.common.back import back_registry
from handlers.trading.main import show_trading
# -----------------------------

router = Router()

@router.message(LocalizedText("btn_demo"))
async def show_demo_mode(message: types.Message, session: AsyncSession, _: Callable, state: FSMContext):
    await state.set_state(TradingState.demo)
    
    # 1. Проверяем, есть ли подключенный аккаунт
    repo = AccountRepo(session)
    account_data = await repo.get_account(message.from_user.id, broker="capital")
    
    # СЦЕНАРИЙ А: Ключей нет
    if not account_data:
        text = _("demo_no_keys_text")
        kb = trading_demo_connect_kb(_)
        await message.answer(text, reply_markup=kb)
        return

    # СЦЕНАРИЙ Б: Ключи есть -> Грузим данные
    wait_msg = await message.answer("⏳ " + _("demo_loading_data"))
    
    # Получаем логин (он теперь есть в account_data, так как мы обновили repo)
    login = account_data.get("account_name", "Unknown")

    # Запрос к API
    real_data, error_msg = await capital_client.check_connection(
        login=login,
        password=account_data['password'], 
        api_key=account_data['api_key']
    )
    
    if error_msg or not real_data:
        await wait_msg.delete()
        # Если ошибка авторизации, возможно ключи протухли
        await message.answer(f"⚠️ {error_msg}\n" + _("demo_auth_error_saved"), reply_markup=trading_demo_connect_kb(_))
        return

    # === ФОРМИРОВАНИЕ ДВОЙНОЙ ТАБЛИЦЫ ===
    
    # Эмодзи для PnL (зеленый если +, красный если -)
    pnl = real_data['pnl']
    pnl_emoji = "🟢" if pnl >= 0 else "🔴"
    pnl_str = f"{pnl_emoji} {pnl:,.2f}"

    text = (
        f"🎮 <b>{_('demo_dashboard_title')}</b>\n\n"
        # Блок 1: Финансы
        f"╔ <b>Balance:</b> <code>{real_data['balance']:,.2f} {real_data['currency']}</code>\n"
        f"╠ <b>Equity:</b> <code>{real_data['equity']:,.2f}</code>\n"
        f"╚ <b>Available:</b> <code>{real_data['available']:,.2f}</code>\n\n"
        
        # Разделитель / Заголовок второго блока
        f"📊 <b>{_('demo_stats_header')}</b>\n\n"
        
        # Блок 2: Статистика
        f"╔ <b>Active Trades:</b> <code>{real_data['positions_count']}</code>\n"
        f"╠ <b>Total P&L:</b> <code>{pnl_str}</code>\n"
        f"╚ <b>Account:</b> <code>{login}</code>"
    )
    
    await wait_msg.delete()
    await message.answer(text, reply_markup=trading_demo_kb(_))

# === РЕГИСТРАЦИЯ ВОЗВРАТА ===
back_registry.register(TradingState.demo, show_trading)
back_registry.register(TradingState.demo_connect_login, show_demo_mode)
back_registry.register(TradingState.demo_connect_password, show_demo_mode)
back_registry.register(TradingState.demo_connect_key, show_demo_mode)