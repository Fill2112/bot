# utils/logger.py

import sys
from loguru import logger

def setup_logger():
    """Настройка логгера для всего проекта."""
    logger.remove()

    # Лог в консоль
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )

    # Лог в файл
    logger.add(
        "logs/bot.log",
        rotation="10 MB",
        retention="1 week",
        level="WARNING",
        compression="zip"
    )
    
    return logger