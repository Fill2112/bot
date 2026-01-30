# utils/system_info.py
import os
import time
import psutil
import datetime

# Запоминаем время старта бота
START_TIME = time.time()

def get_uptime() -> str:
    """Время работы бота"""
    delta = time.time() - START_TIME
    return str(datetime.timedelta(seconds=int(delta)))

def get_ram_usage() -> str:
    """Использование RAM текущим процессом"""
    process = psutil.Process(os.getpid())
    bytes_usage = process.memory_info().rss
    return f"{bytes_usage / 1024 / 1024:.1f} MB"

def get_disk_free() -> str:
    """Свободное место на диске"""
    try:
        usage = psutil.disk_usage('.')
        return f"{usage.free / 1024 / 1024 / 1024:.1f} GB"
    except:
        return "N/A"

def get_logs_size() -> str:
    """Размер файла логов"""
    log_path = "logs/bot.log"
    if os.path.exists(log_path):
        size = os.path.getsize(log_path)
        return f"{size / 1024 / 1024:.2f} MB"
    return "0 MB"

def clear_logs() -> bool:
    """Очистка логов"""
    log_path = "logs/bot.log"
    try:
        # Просто открываем файл в режиме записи и закрываем (стираем содержимое)
        with open(log_path, 'w'):
            pass
        return True
    except:
        return False