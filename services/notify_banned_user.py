from redis.client import Redis
from telegram_bot.keyboards.base import TelegramKeyboard

from schemas.redis import RedisKeys
from schemas.users import UserSchema

from modules.telegram.bot import send_message


banned_keyboard = TelegramKeyboard(one_time=False, inline=True)
banned_keyboard.add_openlink_button(
    label="Обратиться в техподдержку",
    link="https://t.me/white_coin_support"  # Заглушка - заменить на реальную ссылку техподдержки
)
banned_keyboard = banned_keyboard.get_keyboard()


async def notify_banned_user(user_data: UserSchema, redis_cursor: Redis):
    """Уведомляет пользователя о блокировке аккаунта"""

    user_id = user_data.user_id
    redis_key = f"{RedisKeys.NOTIFY_BANNED_USER.value}:{user_id}"

    if redis_cursor.get(redis_key) is None:
        await send_message(
            peer_id=user_id,
            message=f"❌ {user_data.full_name}, ты в бане, данная кнопка для тебя недоступна",
            keyboard=banned_keyboard
        )
        redis_cursor.setex(name=redis_key, value=1, time=10_800)
