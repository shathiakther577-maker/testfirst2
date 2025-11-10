from telegram_bot.keyboards.base import TelegramKeyboard, TelegramKeyboardColor


def add_back_page(
        keyboard: TelegramKeyboard,
        *,
        full_test: bool,
        payload: dict | None
) -> TelegramKeyboard:
    """Добавляет кнопку предыдущая страница"""

    keyboard.add_button(
        label="⏪ Предыдущая страница" if full_test else "⏪",
        color=TelegramKeyboardColor.SECONDARY,
        payload=payload
    )

    return keyboard


def add_next_page(
        keyboard: TelegramKeyboard,
        *,
        full_test: bool,
        payload: dict | None
) -> TelegramKeyboard:
    """Добавляет кнопку следующая страница"""

    keyboard.add_button(
        label="⏩ Следующая страница" if full_test else "⏩",
        color=TelegramKeyboardColor.SECONDARY,
        payload=payload
    )

    return keyboard
