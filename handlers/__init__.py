from aiogram import Router

# === 1. ОБЩИЕ МОДУЛИ (COMMON) ===
from handlers.common.start import router as start_router
from handlers.common.onboarding import router as onboarding_router
from handlers.common.back import router as back_router
from handlers.common.chat_commands import router as chat_commands_router

# === 2. ПРОФИЛЬ (PROFILE) ===
from handlers.profile import main as profile_main
from handlers.profile.settings import main as profile_settings
from handlers.profile.settings.nickname import main as settings_nickname
from handlers.profile.settings.language import main as profile_language
from handlers.profile.settings.notifications import main as settings_notif

from handlers.profile.referral import main as profile_referral
from handlers.profile.referral.list import main as ref_list
from handlers.profile.referral.wallet import main as ref_wallet
from handlers.profile.referral.info import main as ref_info

from handlers.profile.feedback import main as profile_feedback

# === 3. ТРЕЙДИНГ (TRADING) ===
from handlers.trading import main as trading_main
# ВАЖНОЕ ИЗМЕНЕНИЕ: Импортируем весь пакет demo (через __init__.py), 
# а не отдельные файлы внутри него
from handlers.trading import demo as trading_demo

root_router = Router()

# === ПОРЯДОК ПОДКЛЮЧЕНИЯ ===
# 1. Базовые механики
root_router.include_router(start_router)
root_router.include_router(onboarding_router)
root_router.include_router(chat_commands_router)
root_router.include_router(back_router)

# 2. Профиль (вложенные -> главные)
root_router.include_router(profile_language.router)
root_router.include_router(settings_nickname.router)
root_router.include_router(settings_notif.router)
root_router.include_router(profile_settings.router)

root_router.include_router(ref_list.router)
root_router.include_router(ref_wallet.router)
root_router.include_router(ref_info.router)
root_router.include_router(profile_referral.router)
root_router.include_router(profile_feedback.router)
root_router.include_router(profile_main.router)

# 3. Трейдинг
# УБРАЛИ demo_panel и demo_stats отсюда, так как они теперь внутри trading_demo
root_router.include_router(trading_demo.router) 
root_router.include_router(trading_main.router)