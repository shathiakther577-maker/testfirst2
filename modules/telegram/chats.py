from telegram import Bot
from settings import TelegramBotSettings


# Глобальный экземпляр бота
_bot_instance: Bot | None = None


def get_bot() -> Bot:
    """Получить или создать экземпляр бота"""
    global _bot_instance
    if _bot_instance is None:
        _bot_instance = Bot(token=TelegramBotSettings.BOT_TOKEN)
    return _bot_instance


async def get_chat_owner_id(
        chat_id: int
) -> int | None:
    """Возвращает идентификатор создателя чата"""

    bot = get_bot()
    try:
        administrators = await bot.get_chat_administrators(chat_id=chat_id)
        # Ищем создателя (статус 'creator')
        for admin in administrators:
            if admin.status == 'creator':
                return admin.user.id
        # Если создатель не найден, возвращаем первого администратора
        if administrators:
            return administrators[0].user.id
        return None
    except:
        return None

