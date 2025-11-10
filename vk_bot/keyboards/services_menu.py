from telegram_bot.keyboards.base import TelegramKeyboard, TelegramKeyboardColor


def get_services_menu_keyboard() -> str:
    """Возвращает клавиатуру для меню сервисов"""

    keyboard = TelegramKeyboard(one_time=False, inline=False)

    keyboard.add_button(label="Промокоды", color=TelegramKeyboardColor.POSITIVE)
    keyboard.add_button(label="Кланы", color=TelegramKeyboardColor.POSITIVE)
    keyboard.add_line()

    keyboard.add_button(label="Мои чаты", color=TelegramKeyboardColor.POSITIVE)
    keyboard.add_button(label="Статистика", color=TelegramKeyboardColor.POSITIVE)
    keyboard.add_line()

    keyboard.add_button(label="Назад", color=TelegramKeyboardColor.NEGATIVE)

    return keyboard.get_keyboard()
