import copy
import json
import socket
import aiohttp
import hashlib
import traceback
import aiohttp.http_exceptions
import concurrent.futures
from fastapi import APIRouter, Request

from settings import KeksikSettings, VkBotSettings
from databases.postgresql import get_postgresql_connection

from payments.base import BasePayment
from schemas.payments import PaymentSchema, PaymentsName

from modules.databases.users import get_user_data
from modules.vkontakte.bot import get_short_link


class KeksukPayment(BasePayment):

    @staticmethod
    async def get_payment_url(rubles: int) -> str:

        return await get_short_link(f"{KeksikSettings.PAYMENT_URL}#donate_{rubles}")


    @staticmethod
    async def get_payment_balance() -> float:

        try:
            async with aiohttp.ClientSession() as session:

                response = await session.post(
                    url = "https://api.keksik.io/balance",
                    headers = {"Content-Type": "application/json"},
                    json={
                        "v": 1,
                        "group": VkBotSettings.GROUP_ID,
                        "token": KeksikSettings.ACCESS_TOKEN
                    }
                )
                response = await response.json()
                return round(int(response["balance"]) / 100, 2)

        except:
            return 0


    @classmethod
    def _convert_nested_dict_to_primary(cls, source_dict):
        # Не смотрел как работает, взял с прошлого проекта, по возможности улучшил

        if all(not isinstance(value, dict) for value in source_dict.values()):
            return source_dict

        result = {}
        for key, value in source_dict.items():
            if isinstance(value, dict):
                for nested_key, nested_value in cls._convert_nested_dict_to_primary(value).items():
                    result[f"{key}/{nested_key}"] = nested_value
            else:
                result[key] = value

        return result


    @classmethod
    def validate_payment_args(cls, event, **kwargs) -> bool:
        # Не смотрел как работает, взял с прошлого проекта, по возможности улучшил

        request_copy = copy.deepcopy(event)
        request_copy.pop("hash")
        request_copy = cls._convert_nested_dict_to_primary(request_copy)
        request_copy = dict(sorted(request_copy.items()))

        for key, value in request_copy.items():
            if isinstance(value, bool):
                if value is True:
                    request_copy[key] = 1
                else:
                    request_copy[key] = ""
            elif value is None:
                request_copy[key] = ""

        request_copy = ",".join(request_copy.values())
        request_copy += "," + KeksikSettings.CALLBACK_SECRET
        request_copy = hashlib.sha256(request_copy.encode("utf-8")).hexdigest()
        return request_copy == event["hash"]


    @classmethod
    async def handler_payments(cls, event) -> None:

        psql_conect, psql_cursor = get_postgresql_connection()

        try:
            assert cls.validate_payment_args(event)

            tx_id = event["donate"]["id"]
            user_id = int(event["donate"]["user"])
            rubles = float(event["donate"]["amount"])

            payment = PaymentSchema(
                tx_id=tx_id, name=PaymentsName.KEKSIK, user_id=user_id,
                rubles=rubles, coins=cls.get_kit_size(rubles)
            )

            assert not cls.is_duplicate(payment, psql_cursor)

            cls.insert_payment(payment, psql_cursor)
            cls.issue_coins_purchase(user_id, payment.coins, psql_cursor)

            await cls.notify_user(payment)
            await cls.notify_admin(get_user_data(user_id, psql_cursor), payment)

        except:
            traceback.print_exc()

        finally:
            psql_cursor.close()
            psql_conect.close()



keksik_router = APIRouter()


@keksik_router.post("/callback")
async def keksik_callback_handler(request: Request):

    try:
        event = await request.json()

        if event.get("type") == "confirmation":
            return {"status": "ok", "code": KeksikSettings.CONFIRMATION_CODE}

        if event.get("type") == "new_donate" and KeksikSettings.ENABLED:
            await KeksukPayment.handler_payments(event)

    except (
        AssertionError,
        json.decoder.JSONDecodeError,
        aiohttp.http_exceptions.BadStatusLine,
        socket.gaierror,
        concurrent.futures._base.CancelledError
    ):
        pass

    except:
        traceback.print_exc()

    return {"status": "ok"}
