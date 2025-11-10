from telegram_bot.keyboards.base import TelegramKeyboard, TelegramKeyboardColor


def get_admin_menu_keyboard() -> str:
    """Возвращает клавиатуру для меню администраторов"""

    keyboard = TelegramKeyboard(one_time=False, inline=False)

    keyboard.add_button(
        label="Прибыль",
        color=TelegramKeyboardColor.POSITIVE,
        payload={"event": "incomes"}
    )
    keyboard.add_button(
        label="Cтатистика",
        color=TelegramKeyboardColor.POSITIVE,
        payload={"event": "statistics"}
    )
    keyboard.add_button(
        label="Актив",
        color=TelegramKeyboardColor.POSITIVE,
        payload={"event": "active"}
    )
    keyboard.add_line()

    keyboard.add_button(
        label="Топ",
        color=TelegramKeyboardColor.SECONDARY,
        payload={"event": "top_users"}
    )
    keyboard.add_button(
        label="Помощь",
        color=TelegramKeyboardColor.SECONDARY,
        payload={"event": "help"}
    )
    keyboard.add_button(
        label="Рассылка",
        color=TelegramKeyboardColor.SECONDARY,
        payload={"event": "mailing"}
    )
    keyboard.add_line()

    keyboard.add_button(
        label="Везунчики",
        color=TelegramKeyboardColor.SECONDARY,
        payload={"event": "luckys"}
    )
    keyboard.add_button(
        label="Лузеры",
        color=TelegramKeyboardColor.SECONDARY,
        payload={"event": "lusers"}
    )
    keyboard.add_line()

    keyboard.add_button(
        label="Меню",
        color=TelegramKeyboardColor.NEGATIVE,
        payload={"event": "go_main_menu"}
    )

    return keyboard.get_keyboard()
