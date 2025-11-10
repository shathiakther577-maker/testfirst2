from telegram_bot.keyboards.base import TelegramKeyboard, TelegramKeyboardColor


def get_statistics_menu_keyboard() -> str:
    """Возвращает клавиатуру для меню статистики"""

    keyboard = TelegramKeyboard(one_time=False, inline=False)

    keyboard.add_button(
        label="🔝 Топ",
        color=TelegramKeyboardColor.POSITIVE,
        payload={"event": "get_bet_balance_message"}
    )
    keyboard.add_button(
        label="♻ Переводы",
        color=TelegramKeyboardColor.POSITIVE,
        payload={"event": "get_transfers_statistics_message"}
    )
    keyboard.add_line()

    keyboard.add_button(
        label="Назад",
        color=TelegramKeyboardColor.NEGATIVE
    )

    return keyboard.get_keyboard()
