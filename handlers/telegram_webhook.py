import traceback
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import PlainTextResponse
from telegram import Update
from telegram.ext import Application

from settings import TelegramBotSettings
from telegram_bot.routers.telegram_router import bot_event_router


telegram_webhook_router = APIRouter()

# Глобальный экземпляр Application
_application: Application | None = None


def get_application() -> Application:
    """Получить или создать экземпляр Application"""
    global _application
    if _application is None:
        _application = Application.builder().token(TelegramBotSettings.BOT_TOKEN).build()
    return _application


@telegram_webhook_router.post("/webhook", response_class=PlainTextResponse)
async def telegram_webhook_handler(request: Request) -> str:
    """Обработка Telegram webhook"""

    try:
        # Получаем секретный токен из заголовков (опционально)
        secret_token = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
        # Можно добавить проверку секретного токена если нужно
        
        # Парсим Update из JSON
        update_data = await request.json()
        update = Update.de_json(update_data, get_application().bot)

        if update:
            await bot_event_router(update, from_polling=False)

    except Exception as e:
        traceback.print_exc()
        return "error"

    return "ok"

