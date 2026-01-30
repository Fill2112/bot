# states/user_states.py
from aiogram.fsm.state import State, StatesGroup

# --- ONBOARDING (РЕГИСТРАЦИЯ) ---
class OnboardingState(StatesGroup):
    language = State()
    nickname_input = State()
    nickname_confirm = State()
    nickname = State()

RegistrationState = OnboardingState

# --- ПРОФИЛЬ ---
class ProfileState(StatesGroup):
    main = State()
    settings = State()
    language = State()
    settings_notifications = State()
    nick_change_input = State()
    nick_change_confirm = State()
    referral = State()
    referral_wallet = State()
    referral_list = State()
    referral_search = State()
    referral_info = State()
    feedback = State()

# --- ТРЕЙДИНГ ---
class TradingState(StatesGroup):
    main = State()
    
    # Демо режим (Меню)
    demo = State()
    
    # Процесс подключения ключей
    demo_connect_login = State()    # 1. Ввод логина
    demo_connect_password = State() # 2. Ввод пароля
    demo_connect_key = State()      # 3. Ввод API Key
    
    demo_panel = State()
    demo_stats = State()