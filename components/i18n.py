# components/i18n.py
import json
import os
from typing import Dict

class I18n:
    def __init__(self):
        self.locales: Dict[str, Dict[str, str]] = {}
        self.default_lang = "ru"

    def load_locales(self, locales_dir: str = "locales"):
        """Загружает все .json файлы из папки locales."""
        # Проверка, чтобы не падало, если папки нет
        if not os.path.exists(locales_dir):
            print(f"⚠️ Папка {locales_dir} не найдена. Пропускаем загрузку.")
            return

        for filename in os.listdir(locales_dir):
            if filename.endswith(".json"):
                lang_code = filename.split(".")[0]  # ru.json -> ru
                filepath = os.path.join(locales_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        self.locales[lang_code] = json.load(f)
                        print(f"✅ Локаль загружена: {lang_code}")
                except Exception as e:
                    print(f"❌ Ошибка загрузки локали {filename}: {e}")

    def get(self, key: str, lang: str = "ru", **kwargs) -> str:
        """Возвращает текст по ключу."""
        lang_data = self.locales.get(lang, self.locales.get(self.default_lang, {}))
        text = lang_data.get(key, key)
        
        if kwargs:
            try:
                return text.format(**kwargs)
            except KeyError:
                return text
        return text

# Создаем один экземпляр на весь проект
i18n = I18n()

# 🔥 АВТОЗАГРУЗКА: Загружаем языки сразу при запуске бота
i18n.load_locales()