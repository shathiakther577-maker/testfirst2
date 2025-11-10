from datetime import datetime, timedelta

from settings import Temp

from databases.redis import get_redis_cursor
from databases.postgresql import get_postgresql_connection

from schemas.users import UserMenu
from schemas.redis import RedisKeys
from schemas.bonus_repost import ExtraBonusRepost

from services.captcha import CaptchaService
from services.bonus_repost import BonusRepostService

from modules.additional import get_word_case
from modules.registration import first_greeting
from modules.databases.users import get_user_data, update_user_menu, update_user_extra_data
from modules.telegram.bot import send_message
from modules.telegram.users import get_friends_amount, get_followers_amount, \
    get_registration_date


async def handler_wall_repost(event) -> None:
    """Обрабатывает репосты пользователей"""

    user_id = event["object"]["from_id"]
    post_id = event["object"]["copy_history"][0]["id"]

    redis_cursor = get_redis_cursor()
    psql_connect, psql_cursor = get_postgresql_connection()

    if user_id in Temp.GET_BONUS_REPOST:
        return None
    Temp.GET_BONUS_REPOST.append(user_id)

    try:
        user_data = get_user_data(user_id, psql_cursor)
        if user_data is None:
            await first_greeting(user_id, psql_cursor, redis_cursor)

        bonus_post = BonusRepostService.get_bonus_post(post_id, psql_cursor)

        response = None
        keyboard = None
        attachment = None

        if bonus_post is not None and user_id > 0:
            if (
                bonus_post.activations > 0 and
                not BonusRepostService.user_active_post(user_id, post_id, psql_cursor) and
                (
                    await get_friends_amount(user_id) >= 25 or
                    await get_followers_amount(user_id) >= 30
                ) and
                datetime.today() >= await get_registration_date(user_id) + timedelta(days=180)
            ):

                if CaptchaService.is_service_access(
                    user_id, RedisKeys.CAPTCHA_BAN_BONUSREPOST, redis_cursor
                ):
                    attempts_captchas = CaptchaService.get_captcha_attempts(
                        user_id, RedisKeys.CAPTCHA_BONUSREPOST, redis_cursor
                    )

                    if attempts_captchas < 3:
                        response = "Решите капчу чтобы получить бонус за репост. " \
                                   "Укажите правильную последовательность символов"
                        captcha_name, attachment = await CaptchaService.get_captcha()
                        keyboard = CaptchaService.create_captcha_keyboard(captcha_name)

                        update_user_menu(user_id, UserMenu.BONUS_REPOST, psql_cursor)
                        update_user_extra_data(user_id, ExtraBonusRepost(
                            post_id=post_id, captcha_name=captcha_name
                        ), psql_cursor)

                    else:
                        response = "Вы неверно решили капчу 3 раза"

                        CaptchaService.ban_service_access(
                            user_id, RedisKeys.CAPTCHA_BAN_BONUSREPOST, redis_cursor
                        )
                        CaptchaService.del_captcha_attempts(
                            user_id, RedisKeys.CAPTCHA_BONUSREPOST, redis_cursor
                        )

                else:
                    Temp.GET_BONUS_REPOST.remove(user_id)
                    minutes = CaptchaService.get_minutes_ban_access_services(
                        user_id, RedisKeys.CAPTCHA_BAN_BONUSREPOST, redis_cursor
                    ) or 0
                    minutes_word = get_word_case(minutes, ("минуту", "минуты", "минут"))
                    response = f"Доступ к сервису ограничен на {minutes} {minutes_word}"

            else:
                Temp.GET_BONUS_REPOST.remove(user_id)
                response = "😏 Бонус за репост был уже получен или ваш аккаунт не проходит проверку Анти-Фейк"

        await send_message(user_id, response, keyboard, attachment)

    finally:
        psql_cursor.close()
        psql_connect.close()
        redis_cursor.close()
