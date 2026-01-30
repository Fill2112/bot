# config.py

from typing import List, Literal, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    # Telegram
    BOT_TOKEN: SecretStr
    ADMIN_IDS: List[int]
    CHANNEL_ID: int
    SCREENER_CHANNEL_ID: int

    # Database & Redis
    DB_URL: str
    REDIS_URL: str

    # Trading
    TRADING_MODE: Literal["DEMO", "REAL"] = "DEMO"
    
    # Capital.com (General)
    CAPITAL_EMAIL: str
    CAPITAL_PASSWORD: SecretStr
    CAPITAL_API_KEY: SecretStr

    # Bybit (Future)
    BYBIT_API_KEY: Optional[SecretStr] = None
    BYBIT_SECRET: Optional[SecretStr] = None

    # 🔥 Security (Новое поле)
    ENCRYPTION_KEY: SecretStr

    # Настройки чтения .env
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

config = Settings()