from schemas.games import Games


def get_link_game_chat(game: Games) -> str:
    """Возвращает текст ссылкой на чат с игрой"""

    match game:

        case Games.AVIATOR:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.UNDER_7_OVER:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.DICE:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.MEGA_DICE:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.BLACK_TIME:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.WHEEL:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.DOUBLE:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.DREAM_CATCHER:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.CUPS:
            rooms = """
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case Games.LUCKY_COINS:
            rooms = """
                Беседа #1
                https://t.me/white_coin_help  # Заглушка - заменить на реальную ссылку
            """

        case _:
            rooms = "Не получилось найти чат"

    return f"Присоединяйся: \n\n{rooms}"
