from abc import ABC, abstractmethod
from psycopg2.extras import DictCursor

from schemas.users import UserSchema
from schemas.payments import PaymentSchema
from services.notification import NotificationsService, NotifyChats

from modules.additional import format_number
from modules.vkontakte.bot import send_message


class PaymentKits:
    PRICES = {
        15: 15_000,
        48: 50_000,
        95: 100_000,
        235: 250_000,
        460: 500_000,
        900: 1_000_000,
        2_250: 2_500_000,
        4_400: 5_000_000,
        8_500: 10_000_000,
        10_000: 12_000_000
    }  # рубли: Количество коинов


class BasePayment(ABC):

    @staticmethod
    @abstractmethod
    async def get_payment_url(**kwargs) -> str:
        """Возвращает ссылку для пополнения"""
        ...


    @staticmethod
    @abstractmethod
    async def get_payment_balance() -> int:
        """Возвращает баланс в платежной системе"""
        ...


    @classmethod
    @abstractmethod
    def validate_payment_args(cls, event, **kwargs) -> bool:
        """Валидирует полученный платеж"""
        ...


    @classmethod
    @abstractmethod
    async def handler_payments(cls, event) -> None:
        """Обрабатывает полученные платежи"""
        ...


    @staticmethod
    def get_kit_size(rubles: int) -> int:
        """Возвращает количество коинов которое нужно начислить за пополнение"""

        coins = 0

        for key, value in PaymentKits.PRICES.items():
            if rubles >= key:
                coins = value

        return coins


    @staticmethod
    def is_duplicate(payment: PaymentSchema, psql_cursor: DictCursor) -> bool:
        """Возвращает True если данная транзакция уже есть"""

        psql_cursor.execute("""
            SELECT accepted_at FROM payments
            WHERE tx_id = %(tx_id)s AND name = %(name)s
        """, payment.dict())


    @staticmethod
    def insert_payment(payment: PaymentSchema, psql_cursor: DictCursor) -> None:
        """Записывает пополнение в базу данных"""

        psql_cursor.execute("""
            INSERT INTO payments (tx_id, name, user_id, rubles, coins)
            VALUES (%(tx_id)s, %(name)s, %(user_id)s, %(rubles)s, %(coins)s)
        """, payment.dict())


    @staticmethod
    async def notify_user(payment: PaymentSchema) -> None:
        """Оповещает пользователя о пополнении аккаунта"""

        await send_message(
            peer_id=payment.user_id,
            message=f"""
                🔥 Поступил платёж {payment.rubles} ₽.
                🚀 {format_number(payment.coins)} BC уже на вашем балансе!
            """
        )


    @staticmethod
    async def notify_admin(user_data: UserSchema, payment: PaymentSchema) -> None:
        """Оповещает администраторов о пополнении аккаунта"""

        await NotificationsService.send_notification(
            chat=NotifyChats.MAIN,
            message=f"🔥 {user_data.vk_name} купил {format_number(payment.coins)} ВС, отправил на {payment.name.capitalize()} {payment.rubles}"
        )


    @staticmethod
    def issue_coins_purchase(user_id: int, coins: int, psql_cursor: DictCursor) -> None:
        """Начисляет коины за покупку"""

        psql_cursor.execute("""
            UPDATE users
            SET coins = coins + %(coins)s,
                coins_purchased = coins_purchased + %(coins)s
            WHERE user_id = %(user_id)s
        """, {
            "coins": coins,
            "user_id": user_id
        })
