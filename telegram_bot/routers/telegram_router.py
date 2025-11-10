from telegram import Update
from telegram_bot.routers.handler_messages import handler_messages
from telegram_bot.routers.handler_callback import handler_callback


async def bot_event_router(update: Update, from_polling: bool = False) -> None:
    """Направляет Telegram update на обработку"""

    if update.message:
        # Обрабатываем обычное сообщение
        await handler_messages(update)
    
    elif update.callback_query:
        # Обрабатываем callback query (нажатие на inline кнопку)
        await handler_callback(update)

