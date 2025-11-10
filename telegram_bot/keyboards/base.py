import json
import hashlib
from typing import Optional
from databases.redis import get_redis_cursor


class TelegramKeyboardColor:
    """Цвета кнопок (для совместимости с VkKeyboardColor)"""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    POSITIVE = "positive"
    NEGATIVE = "negative"
    DEFAULT = "default"


class TelegramKeyboard:
    """Клавиатура для Telegram (аналог VkKeyboard)"""

    def __init__(self, one_time: bool = False, inline: bool = False):
        """
        :param one_time: В Telegram не используется, оставлено для совместимости
        :param inline: True для InlineKeyboardMarkup, False для ReplyKeyboardMarkup
        """
        self.inline = inline
        self.buttons = []

    def add_button(
            self,
            label: str,
            color: str = TelegramKeyboardColor.DEFAULT,
            payload: Optional[dict] = None
    ) -> None:
        """Добавляет кнопку в текущую строку"""

        # Если текущая строка пуста, создаем новую
        if not self.buttons or len(self.buttons[-1]) == 0:
            self.buttons.append([])

        # Подготовка payload для callback_data
        callback_data = None
        if payload:
            payload_str = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
            
            # Если payload > 64 байта, используем Redis
            if len(payload_str.encode('utf-8')) > 64:
                # Создаем hash
                hash_key = hashlib.md5(payload_str.encode('utf-8')).hexdigest()
                # Сохраняем в Redis
                redis_cursor = get_redis_cursor()
                redis_cursor.setex(f"callback_payload:{hash_key}", 3600, payload_str)  # TTL 1 час
                callback_data = f"hash:{hash_key}"
            else:
                callback_data = payload_str

        button_data = {
            "action": {
                "type": "text",
                "label": label
            }
        }

        if callback_data:
            button_data["action"]["payload"] = callback_data

        self.buttons[-1].append(button_data)

    def add_openlink_button(
            self,
            label: str,
            link: str
    ) -> None:
        """Добавляет кнопку с ссылкой (для inline клавиатур)"""

        # Если текущая строка пуста, создаем новую
        if not self.buttons or len(self.buttons[-1]) == 0:
            self.buttons.append([])

        button_data = {
            "action": {
                "type": "open_link",
                "label": label,
                "link": link
            }
        }

        self.buttons[-1].append(button_data)

    def add_line(self) -> None:
        """Добавляет новую строку кнопок"""

        # Добавляем пустую строку, если текущая не пуста
        if self.buttons and len(self.buttons[-1]) > 0:
            self.buttons.append([])

    def get_keyboard(self) -> str:
        """Возвращает клавиатуру в формате JSON строки (совместимо с VK форматом)"""

        keyboard_data = {
            "one_time": False,
            "inline": self.inline,
            "buttons": self.buttons
        }

        return json.dumps(keyboard_data, ensure_ascii=False)

    def get_empty_keyboard(self) -> str:
        """Возвращает пустую клавиатуру (для удаления клавиатуры)"""

        keyboard_data = {
            "one_time": False,
            "inline": False,
            "buttons": []
        }

        return json.dumps(keyboard_data, ensure_ascii=False)

