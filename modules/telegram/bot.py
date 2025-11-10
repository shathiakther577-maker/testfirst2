import json
import random
import aiohttp
from aiohttp import ClientSession
import concurrent
from typing import Optional
from telegram import Bot
from telegram.constants import ParseMode
from settings import TelegramBotSettings


# Глобальный экземпляр бота (будет инициализирован при первом использовании)
_bot_instance: Optional[Bot] = None


def get_bot() -> Bot:
    """Получить или создать экземпляр бота"""
    global _bot_instance
    if _bot_instance is None:
        _bot_instance = Bot(token=TelegramBotSettings.BOT_TOKEN)
    return _bot_instance


async def send_message(
        peer_id: int,
        message: str | None = None,
        keyboard: str | None = None,
        attachment: str | None = None,
        sticker_id: int | None = None,
        mention: bool = False
) -> int | dict | None:
    """Отправляет сообщения в Telegram"""

    if message is None and attachment is None and sticker_id is None:
        return

    bot = get_bot()

    try:
        # Обработка сообщения
        if message is not None:
            # Удаление пробелов в начале каждой строки
            message = message.split("\n")
            new_message = []
            for i in message:
                new_message.append(i.strip())
            message = "\n".join(new_message)
        else:
            message = ""

        # Парсинг клавиатуры
        reply_markup = None
        if keyboard is not None:
            try:
                keyboard_data = json.loads(keyboard)
                if keyboard_data.get("inline"):
                    from telegram import InlineKeyboardMarkup, InlineKeyboardButton
                    buttons = []
                    for row in keyboard_data.get("buttons", []):
                        row_buttons = []
                        for button in row:
                            row_buttons.append(InlineKeyboardButton(
                                text=button.get("action", {}).get("label", ""),
                                callback_data=button.get("action", {}).get("payload", "")
                            ))
                        if row_buttons:
                            buttons.append(row_buttons)
                    if buttons:
                        reply_markup = InlineKeyboardMarkup(buttons)
                else:
                    from telegram import ReplyKeyboardMarkup, KeyboardButton
                    buttons = []
                    for row in keyboard_data.get("buttons", []):
                        row_buttons = []
                        for button in row:
                            row_buttons.append(KeyboardButton(
                                text=button.get("action", {}).get("label", "")
                            ))
                        if row_buttons:
                            buttons.append(row_buttons)
                    if buttons:
                        reply_markup = ReplyKeyboardMarkup(buttons, resize_keyboard=True)
            except:
                pass

        # Обработка вложений (фото, документы)
        photo = None
        document = None
        if attachment:
            # В Telegram attachment может быть file_id
            if attachment.startswith("photo") or attachment.startswith("file_id:"):
                photo = attachment.replace("file_id:", "")
            elif attachment.startswith("doc") or attachment.startswith("document:"):
                document = attachment.replace("document:", "")

        # Отправка сообщения
        if len(message) > 4096:
            # Разбиваем длинное сообщение
            last_space = message[:4096].rindex(" ")
            first_part = message[:last_space]
            result = await bot.send_message(
                chat_id=peer_id,
                text=first_part,
                reply_markup=reply_markup,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True
            )
            # Отправляем остаток
            if attachment or sticker_id:
                return await send_message(peer_id, message[last_space:], attachment=attachment, sticker_id=sticker_id)
            return result.message_id
        else:
            if photo:
                result = await bot.send_photo(
                    chat_id=peer_id,
                    photo=photo,
                    caption=message if message else None,
                    reply_markup=reply_markup,
                    parse_mode=ParseMode.HTML
                )
                return result.message_id
            elif document:
                result = await bot.send_document(
                    chat_id=peer_id,
                    document=document,
                    caption=message if message else None,
                    reply_markup=reply_markup,
                    parse_mode=ParseMode.HTML
                )
                return result.message_id
            elif sticker_id:
                result = await bot.send_sticker(
                    chat_id=peer_id,
                    sticker=sticker_id,
                    reply_markup=reply_markup
                )
                return result.message_id
            else:
                result = await bot.send_message(
                    chat_id=peer_id,
                    text=message,
                    reply_markup=reply_markup,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=True,
                    disable_notification=not mention
                )
                return result.message_id

    except (concurrent.futures._base.CancelledError):  # noqa
        return {"error": "aiohttp concurrent.futures._base.CancelledError"}

    except Exception as e:
        return {"error": f"telegram is not available: {str(e)}"}


async def send_mailing_message(
        *,
        session: ClientSession,
        peer_ids: list[int],
        message: str | None = None,
        keyboard: str | None = None,
        attachment: str | None = None,
) -> None:
    """Отправляет массовые сообщения в Telegram"""

    bot = get_bot()
    
    # Парсинг клавиатуры
    reply_markup = None
    if keyboard is not None:
        try:
            keyboard_data = json.loads(keyboard)
            if keyboard_data.get("inline"):
                from telegram import InlineKeyboardMarkup, InlineKeyboardButton
                buttons = []
                for row in keyboard_data.get("buttons", []):
                    row_buttons = []
                    for button in row:
                        action = button.get("action", {})
                        action_type = action.get("type", "text")
                        label = action.get("label", "")
                        
                        if action_type == "open_link":
                            row_buttons.append(InlineKeyboardButton(
                                text=label,
                                url=action.get("link", "")
                            ))
                        else:
                            payload = action.get("payload", "")
                            row_buttons.append(InlineKeyboardButton(
                                text=label,
                                callback_data=payload if payload else ""
                            ))
                    if row_buttons:
                        buttons.append(row_buttons)
                if buttons:
                    reply_markup = InlineKeyboardMarkup(buttons)
        except:
            pass

    # Отправка в каждый чат
    for peer_id in peer_ids:
        try:
            if attachment:
                if attachment.startswith("photo") or attachment.startswith("file_id:"):
                    photo = attachment.replace("file_id:", "")
                    await bot.send_photo(
                        chat_id=peer_id,
                        photo=photo,
                        caption=message,
                        reply_markup=reply_markup,
                        parse_mode=ParseMode.HTML
                    )
                elif attachment.startswith("doc") or attachment.startswith("document:"):
                    document = attachment.replace("document:", "")
                    await bot.send_document(
                        chat_id=peer_id,
                        document=document,
                        caption=message,
                        reply_markup=reply_markup,
                        parse_mode=ParseMode.HTML
                    )
            else:
                await bot.send_message(
                    chat_id=peer_id,
                    text=message,
                    reply_markup=reply_markup,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=True
                )
        except:
            pass


async def delete_message(message_id: int, chat_id: int) -> int | None:
    """Удаляет отправленные сообщения"""

    bot = get_bot()
    try:
        await bot.delete_message(chat_id=chat_id, message_id=message_id)
        return message_id
    except:
        return None


async def send_keyboard(chat_id: int, keyboard: str) -> None:
    """Отправляет клавиатуру без сообщения"""

    bot = get_bot()
    try:
        # Парсинг клавиатуры
        keyboard_data = json.loads(keyboard)
        reply_markup = None
        
        if keyboard_data.get("inline"):
            from telegram import InlineKeyboardMarkup, InlineKeyboardButton
            buttons = []
            for row in keyboard_data.get("buttons", []):
                row_buttons = []
                for button in row:
                    row_buttons.append(InlineKeyboardButton(
                        text=button.get("action", {}).get("label", ""),
                        callback_data=button.get("action", {}).get("payload", "")
                    ))
                if row_buttons:
                    buttons.append(row_buttons)
            if buttons:
                reply_markup = InlineKeyboardMarkup(buttons)
        else:
            from telegram import ReplyKeyboardMarkup, KeyboardButton
            buttons = []
            for row in keyboard_data.get("buttons", []):
                row_buttons = []
                for button in row:
                    row_buttons.append(KeyboardButton(
                        text=button.get("action", {}).get("label", "")
                    ))
                if row_buttons:
                    buttons.append(row_buttons)
            if buttons:
                reply_markup = ReplyKeyboardMarkup(buttons, resize_keyboard=True)
        
        # Отправляем пустое сообщение и сразу удаляем
        result = await bot.send_message(
            chat_id=chat_id,
            text=" ",
            reply_markup=reply_markup
        )
        await bot.delete_message(chat_id=chat_id, message_id=result.message_id)
    except:
        pass


async def upload_photo(photo) -> str:
    """Загружает фото в Telegram и возвращает file_id"""

    bot = get_bot()
    try:
        from telegram import InputFile
        
        # Получаем chat_id для загрузки (можно использовать UPLOAD_CHAT_ID или любой другой чат)
        upload_chat_id = TelegramBotSettings.UPLOAD_CHAT_ID
        if not upload_chat_id:
            # Если не указан, используем первый доступный чат из NotifyChats
            from settings import NotifyChats
            upload_chat_id = NotifyChats.MAIN
        
        # Если photo - это file-like объект
        if hasattr(photo, 'read'):
            photo_file = InputFile(photo)
            result = await bot.send_photo(chat_id=upload_chat_id, photo=photo_file)
        else:
            # Если это путь к файлу
            with open(photo, 'rb') as f:
                photo_file = InputFile(f)
                result = await bot.send_photo(chat_id=upload_chat_id, photo=photo_file)
        
        # Возвращаем file_id
        if result.photo:
            return f"file_id:{result.photo[-1].file_id}"
        return ""
    except Exception as e:
        return ""


async def upload_document(
        document_path: str,
        document_name: str | None = None
) -> str:
    """Загружает документ в Telegram и возвращает file_id"""

    bot = get_bot()
    try:
        from telegram import InputFile
        
        # Получаем chat_id для загрузки
        upload_chat_id = TelegramBotSettings.UPLOAD_CHAT_ID
        if not upload_chat_id:
            from settings import NotifyChats
            upload_chat_id = NotifyChats.MAIN
        
        with open(document_path, 'rb') as f:
            doc_file = InputFile(f, filename=document_name)
            result = await bot.send_document(
                chat_id=upload_chat_id,
                document=doc_file
            )
        
        if result.document:
            return f"document:{result.document.file_id}"
        return ""
    except Exception as e:
        return ""


async def get_short_link(url: str) -> str | dict:
    """Возвращает сокращенную ссылку (можно использовать bit.ly или вернуть URL как есть)"""

    # Для простоты возвращаем URL как есть
    # Можно добавить интеграцию с bit.ly API если нужно
    return url


async def publish_post(
        message: str,
        attachment: str | None = None
) -> None:
    """Публикует пост в канал Telegram"""

    bot = get_bot()
    try:
        # Нужно указать CHANNEL_ID в настройках
        channel_id = getattr(TelegramBotSettings, 'CHANNEL_ID', None)
        if not channel_id:
            return

        message = "\n".join([x.strip() for x in message.split("\n")])
        
        if attachment:
            if attachment.startswith("photo") or attachment.startswith("file_id:"):
                photo = attachment.replace("file_id:", "")
                await bot.send_photo(
                    chat_id=channel_id,
                    photo=photo,
                    caption=message,
                    parse_mode=ParseMode.HTML
                )
            elif attachment.startswith("doc") or attachment.startswith("document:"):
                document = attachment.replace("document:", "")
                await bot.send_document(
                    chat_id=channel_id,
                    document=document,
                    caption=message,
                    parse_mode=ParseMode.HTML
                )
        else:
            await bot.send_message(
                chat_id=channel_id,
                text=message,
                parse_mode=ParseMode.HTML
            )
    except:
        pass


async def is_user_in_group(user_id: int, chat_id: int) -> bool:
    """Проверяет является ли пользователь членом группы"""

    bot = get_bot()
    try:
        member = await bot.get_chat_member(chat_id=chat_id, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

