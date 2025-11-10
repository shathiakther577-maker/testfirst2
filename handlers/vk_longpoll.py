import json
import socket
import requests
import traceback
import aiohttp.http_exceptions

import vk_api
from vk_api.bot_longpoll import VkBotLongPoll

from settings import VkBotSettings
from vk_bot.routers.vk_router import bot_event_router


async def vk_longpoll() -> None:
    """Обработка запросов longpoll"""

    vk = vk_api.VkApi(token=VkBotSettings.GROUP_ACCESS_TOKEN)
    vk_longpoll = VkBotLongPoll(vk, VkBotSettings.GROUP_ID)

    while True:
        try:
            for event in vk_longpoll.listen():
                await bot_event_router(event.raw, from_longpoll=True)

        except (json.decoder.JSONDecodeError, aiohttp.http_exceptions.BadStatusLine,
                socket.gaierror, requests.exceptions.ConnectionError):
            continue

        except:
            traceback.print_exc()
