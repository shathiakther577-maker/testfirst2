import traceback
from telegram import Update
from telegram.ext import Application, MessageHandler, CallbackQueryHandler, filters

from settings import TelegramBotSettings
from telegram_bot.routers.telegram_router import bot_event_router


async def handle_update(update: Update, context) -> None:
    """Обработчик обновлений для polling"""
    try:
        await bot_event_router(update, from_polling=True)
    except Exception as e:
        traceback.print_exc()


async def telegram_polling() -> None:
    """Обработка запросов через polling"""

    application = Application.builder().token(TelegramBotSettings.BOT_TOKEN).build()

    # Регистрируем обработчики
    application.add_handler(MessageHandler(filters.ALL, handle_update))
    application.add_handler(CallbackQueryHandler(handle_update))

    # Запускаем polling
    await application.initialize()
    await application.start()
    await application.updater.start_polling()
    
    # Бесконечный цикл для polling
    import asyncio
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()

