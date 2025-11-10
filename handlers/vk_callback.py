import json
import socket
import requests
import traceback
import concurrent.futures
import aiohttp.http_exceptions

from fastapi import APIRouter, Request
from fastapi.responses import PlainTextResponse
from vk_bot.routers.vk_router import bot_event_router


vk_callback_router = APIRouter()


@vk_callback_router.post("/callback", response_class=PlainTextResponse)
async def vk_callback_handler(request: Request) -> str:
    """Обработка vk-callback"""

    try:
        if request.headers.get("X-Retry-Counter") is None:
            event = await request.json()
            response = await bot_event_router(event)
            if response is not None:
                return response

    except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectionError,
            socket.gaierror, json.decoder.JSONDecodeError, aiohttp.http_exceptions.BadStatusLine,
            concurrent.futures._base.CancelledError):
        pass

    except:
        traceback.print_exc()

    return "ok"
