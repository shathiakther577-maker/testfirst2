from telegram_bot.keyboards.base import TelegramKeyboard, TelegramKeyboardColor


def get_promocode_menu_keyboard() -> str:
    """Возвращает клавиатуру для меню промокодов"""

    keyboard = TelegramKeyboard(one_time=False, inline=False)

    keyboard.add_button(label="Активировать промокод", color=TelegramKeyboardColor.POSITIVE)
    keyboard.add_line()

    keyboard.add_button(label="Создать промокод", color=TelegramKeyboardColor.SECONDARY)
    keyboard.add_line()

    keyboard.add_button(label="Информация о промокодах", color=TelegramKeyboardColor.SECONDARY)
    keyboard.add_line()

    keyboard.add_button(label="Назад", color=TelegramKeyboardColor.NEGATIVE)

    return keyboard.get_keyboard()
