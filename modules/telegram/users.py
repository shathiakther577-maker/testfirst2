import re
from datetime import datetime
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


async def get_user_data(user: int | str) -> list | dict:
    """Возвращает данные пользователя из Telegram
       :param user: идентификатор пользователя или username
    """

    bot = get_bot()
    try:
        chat = await bot.get_chat(chat_id=user)
        return {
            "id": chat.id,
            "first_name": chat.first_name or "",
            "last_name": chat.last_name or "",
            "username": chat.username or "",
            "is_bot": chat.is_bot if hasattr(chat, 'is_bot') else False
        }
    except:
        return {"error": "telegram is not available"}


async def get_user_name(user_id: int) -> tuple[str, str, str]:
    """Возвращает (имя, фамилию, полное имя) пользователя в Telegram"""

    bot = get_bot()
    try:
        chat = await bot.get_chat(chat_id=user_id)
        first_name = chat.first_name or ""
        last_name = chat.last_name or ""
        full_name = f"{first_name} {last_name}".strip() or "Пользователь"
        return first_name, last_name, full_name
    except:
        return "Пользователь", "", "Пользователь"


def get_user_from_link(link: str | int) -> str:
    """Возвращает идентификатор или username пользователя из ссылки Telegram"""

    if isinstance(link, int):
        return str(link)

    # Удаляем пробелы и приводим к нижнему регистру
    link = link.strip().lower()
    
    # Убираем префиксы t.me/ или @
    if link.startswith("t.me/"):
        link = link[5:]
    elif link.startswith("@") or link.startswith("telegram.me/"):
        link = link.replace("@", "").replace("telegram.me/", "")
    
    # Убираем параметры после ?
    if "?" in link:
        link = link.split("?")[0]
    
    return link


async def get_user_id(link: str) -> int | None:
    """Возвращает идентификатор пользователя по ссылке"""

    try:
        username = get_user_from_link(link)
        
        # Если это уже числовой ID
        if username.isdigit():
            return int(username)
        
        # Пытаемся получить по username
        bot = get_bot()
        chat = await bot.get_chat(chat_id=f"@{username}")
        return chat.id
    except:
        return None


async def get_user_friends(user_id: int) -> list[int | None]:
    """Возвращает список друзей (недоступно в Telegram, возвращаем пустой список)"""

    return []


async def get_friends_amount(user_id: int) -> int:
    """Возвращает количество друзей пользователя (недоступно в Telegram)"""

    return 0


async def get_followers_amount(user_id: int) -> int:
    """Возвращает количество подписчиков (для каналов)"""

    bot = get_bot()
    try:
        chat = await bot.get_chat(chat_id=user_id)
        if hasattr(chat, 'member_count') and chat.member_count:
            return chat.member_count
        # Для каналов можно использовать get_chat_member_count
        if chat.type in ['channel', 'supergroup']:
            return await bot.get_chat_member_count(chat_id=user_id)
        return 0
    except:
        return 0


async def get_registration_date(user_id: int) -> datetime:
    """Возвращает дату регистрации (недоступно в Telegram, возвращаем текущую дату)"""

    return datetime.today()


async def kick_user_from_chat(
        user_id: int,
        chat_id: int
) -> None:
    """Исключает пользователя из чата"""

    bot = get_bot()
    try:
        await bot.ban_chat_member(chat_id=chat_id, user_id=user_id)
        # Можно сразу разбанить, чтобы пользователь мог вернуться по ссылке
        await bot.unban_chat_member(chat_id=chat_id, user_id=user_id, only_if_banned=True)
    except:
        pass

