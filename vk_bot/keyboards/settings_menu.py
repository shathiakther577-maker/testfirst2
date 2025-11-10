from telegram_bot.keyboards.base import TelegramKeyboard, TelegramKeyboardColor

from schemas.users import UserSchema


def get_settings_menu_keyboard(user_data: UserSchema) -> str:
    """Возвращает клавиатуру для меню настроек"""

    keyboard = TelegramKeyboard(one_time=False, inline=False)

    keyboard.add_button(
        label="Показывать баланс",
        color=TelegramKeyboardColor.POSITIVE if user_data.show_balance else TelegramKeyboardColor.NEGATIVE
    )
    keyboard.add_button(
        label="Рассылка",
        color=TelegramKeyboardColor.POSITIVE if user_data.mailing else TelegramKeyboardColor.NEGATIVE
    )
    keyboard.add_line()

    keyboard.add_button(
        label="Получить ключ api",
        color=TelegramKeyboardColor.SECONDARY
    )
    keyboard.add_button(
        label="Обновить ключ api",
        color=TelegramKeyboardColor.SECONDARY
    )
    keyboard.add_line()

    keyboard.add_button(
        label="Ник",
        color=TelegramKeyboardColor.POSITIVE
    )
    keyboard.add_button(
        label="Тег клана",
        color=TelegramKeyboardColor.POSITIVE if user_data.show_clan_tag else TelegramKeyboardColor.NEGATIVE
    )
    keyboard.add_line()

    keyboard.add_button(
        label="Назад",
        color=TelegramKeyboardColor.NEGATIVE
    )

    return keyboard.get_keyboard()
