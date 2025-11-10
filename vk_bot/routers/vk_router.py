from settings import VkBotSettings

from vk_bot.routers.handler_messages import handler_messages
from vk_bot.routers.handler_wall_repost import handler_wall_repost


async def bot_event_router(event, from_longpoll=False):
    """Направляет event на обработку"""

    if event.get("type") == "confirmation":
        return VkBotSettings.GROUP_CALLBACK_CONFIRM_RESPONSE

    if event.get("secret") != VkBotSettings.GROUP_CALLBACK_SECRET and from_longpoll is False:
        return None

    if event["type"] == "message_new":
        await handler_messages(event)

    elif event["type"] == "wall_repost":
        await handler_wall_repost(event)
