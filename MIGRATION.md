# Миграция бота с VK на Telegram

## Выполненные этапы

### ✅ Этап 1: Создание Telegram-обертки
- Создан модуль `modules/telegram/` с файлами:
  - `bot.py` - функции отправки сообщений, загрузки файлов
  - `users.py` - работа с пользователями через Bot API
  - `chats.py` - работа с чатами
- Добавлен класс `TelegramBotSettings` в `settings.py`
- Удален класс `VkBotSettings`

### ✅ Этап 2: Создание Telegram роутеров и обработчиков
- Создан `telegram_bot/routers/telegram_router.py` - основной роутер
- Создан `telegram_bot/routers/handler_messages.py` - обработка сообщений
- Создан `telegram_bot/routers/handler_callback.py` - обработка callback queries
- Создан `handlers/telegram_polling.py` - polling через Application
- Создан `handlers/telegram_webhook.py` - FastAPI роутер для webhook
- Обновлен `root_router.py` - добавлен Telegram webhook, удален VK callback

### ✅ Этап 3: Адаптация клавиатур
- Создан `telegram_bot/keyboards/base.py` с классом `TelegramKeyboard`
- Реализована поддержка больших payload через Redis (hash)
- Добавлен метод `get_empty_keyboard()`

### ✅ Этап 4: Обновление настроек и зависимостей
- Обновлен `requirements.txt` - удален `vk-api==11.9.9`, добавлен `python-telegram-bot==20.7`
- Начата замена импортов `modules.vkontakte` -> `modules.telegram`

## Оставшиеся задачи

### ⚠️ Завершение замены импортов

Необходимо заменить во всех файлах:

1. **Импорты клавиатур** (36 файлов осталось):
   ```python
   # Было:
   from vk_api.keyboard import VkKeyboard, VkKeyboardColor
   
   # Должно быть:
   from telegram_bot.keyboards.base import TelegramKeyboard, TelegramKeyboardColor
   ```
   
   И заменить все использования:
   - `VkKeyboard` -> `TelegramKeyboard`
   - `VkKeyboardColor` -> `TelegramKeyboardColor`

2. **Импорты модулей** (около 40 файлов осталось):
   ```python
   # Было:
   from modules.vkontakte.bot import send_message
   from modules.vkontakte.users import get_user_name
   from modules.vkontakte.chats import get_chat_owner_id
   
   # Должно быть:
   from modules.telegram.bot import send_message
   from modules.telegram.users import get_user_name
   from modules.telegram.chats import get_chat_owner_id
   ```

### Файлы, требующие замены импортов:

**Клавиатуры:**
- `games/dice.py`, `games/lucky_coins.py`, `games/wheel.py`, `games/cups.py`
- `games/dream_catcher.py`, `games/under_7_over.py`, `games/black_time.py`
- `games/double.py`, `games/rates.py`, `games/aviator.py`, `games/mega_dice.py`
- `vk_bot/keyboards/*.py` (все файлы)
- `services/transfer_coins.py`, `services/clans.py`, `services/chats.py`, `services/captcha.py`
- `services/notify_banned_user.py`
- `vk_bot/handlers/main_menu.py`, `vk_bot/handlers/transfer_coins_menu.py`
- `tops/*.py` (все файлы)

**Модули:**
- `background_workers.py`
- `vk_bot/routers/handler_wall_repost.py`
- `vk_bot/modules/*.py` (все файлы)
- `services/promocode.py`, `services/notification.py`, `services/bonus_repost.py`
- `games/rates.py`, `games/dream_catcher.py`, `games/cups.py`, `games/black_time.py`, `games/aviator.py`
- `payments/keksik.py`, `payments/base.py`
- `tops/*.py` (все файлы)

### ⚠️ Адаптация специфичных функций

1. **Упоминания пользователей:**
   - VK: `[id123|Name]` -> Telegram: `@username` или имя
   - Обновить `UserSchema.format_vk_name()` -> универсальный метод

2. **Ссылки:**
   - VK: `vk.me/club123` -> Telegram: `t.me/username`
   - Обновить парсинг в `modules/telegram/users.py`

3. **Работа с чатами:**
   - VK: `peer_id > 2E9` -> Telegram: `chat_id < 0`
   - Проверки уже обновлены в `handler_messages.py`

4. **Загрузка файлов:**
   - VK: `photo123_456_abc` -> Telegram: `file_id`
   - Адаптировано в `modules/telegram/bot.py`

5. **Публикация постов:**
   - VK: `wall.post` -> Telegram: отправка в канал
   - Адаптировано в `modules/telegram/bot.py`

6. **Репосты:**
   - VK: `wall_repost` событие -> Telegram: `forward_from`
   - Адаптировать `vk_bot/routers/handler_wall_repost.py` или удалить

7. **Мини-приложения:**
   - VK Mini Apps -> Telegram Web Apps
   - Адаптировать или удалить функциональность

### ⚠️ Удаление VK кода

После завершения миграции удалить:
- `modules/vkontakte/` - вся директория
- `handlers/vk_longpoll.py`
- `handlers/vk_callback.py`
- `vk_bot/routers/vk_router.py`
- `vk_bot/routers/handler_wall_repost.py` (или адаптировать)

## Настройка

1. Установить зависимости:
   ```bash
   pip install -r requirements.txt
   ```

2. Создать `.env` файл с настройками:
   ```
   TELEGRAM_BOT_TOKEN=your_bot_token
   TELEGRAM_BOT_USERNAME=your_bot_username
   TELEGRAM_CHANNEL_ID=your_channel_id (опционально)
   ```

3. Запустить бота:
   - Для polling: `python handlers/telegram_polling.py`
   - Для webhook: настроить FastAPI приложение

## Важные замечания

### Ограничения Telegram:
- **Payload размер:** максимум 64 байта для callback_data
  - Решение: используется Redis для хранения больших payload (ключ: hash, значение: полный payload)
- **Нет друзей API:** возвращается пустой список
- **Нет статистики API:** используется собственная система
- **Формат Chat ID:** группы имеют отрицательный ID (`chat_id < 0`)

### Отличия от VK:
- Chat ID: личные сообщения `> 0`, группы `< 0` (в VK группы `> 2E9`)
- Payload: строка максимум 64 байта (в VK JSON любого размера)
- Клавиатуры: InlineKeyboardMarkup/ReplyKeyboardMarkup (в VK VkKeyboard)
- Файлы: file_id (в VK photo123_456_abc)

## Команды для завершения миграции

### Массовая замена импортов клавиатур:
```bash
# PowerShell
Get-ChildItem -Recurse -Include *.py | ForEach-Object {
    (Get-Content $_.FullName) -replace 'from vk_api.keyboard import VkKeyboard, VkKeyboardColor', 'from telegram_bot.keyboards.base import TelegramKeyboard, TelegramKeyboardColor' -replace 'VkKeyboard', 'TelegramKeyboard' -replace 'VkKeyboardColor', 'TelegramKeyboardColor' | Set-Content $_.FullName
}
```

### Массовая замена импортов модулей:
```bash
# PowerShell
Get-ChildItem -Recurse -Include *.py | ForEach-Object {
    (Get-Content $_.FullName) -replace 'from modules.vkontakte', 'from modules.telegram' | Set-Content $_.FullName
}
```

## Тестирование

После завершения миграции проверить:
- ✅ Все игры работают
- ✅ Ставки принимаются и обрабатываются
- ✅ Клавиатуры отображаются корректно
- ✅ Работа в личных сообщениях
- ✅ Работа в группах
- ✅ Админ-панель функционирует
- ✅ Кланы работают
- ✅ Топы отображаются
- ✅ Платежи обрабатываются
- ✅ Нет ошибок импортов

