# handlers/trading/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable

from handlers.keyboards.trading import trading_kb
from states.user_states import TradingState
from filters.localized_text import LocalizedText

from handlers.common.back import back_registry
# ИЗМЕНЕНИЕ: Импортируем nav_start
from handlers.common.navigation import nav_start

router = Router()

@router.message(LocalizedText("btn_trading"))
async def show_trading(message: types.Message, _: Callable, state: FSMContext):
    await state.set_state(TradingState.main)
    
    await message.answer(
        text=_("trading_title"),
        reply_markup=trading_kb(_)
    )

# ИЗМЕНЕНИЕ: Регистрируем nav_start вместо cmd_start
back_registry.register(TradingState.main, nav_start)