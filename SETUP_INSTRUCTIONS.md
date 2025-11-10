# Инструкция по настройке проекта

## 1. Создание .env файла

Скопируйте `.env.example` в `.env` и заполните значения:

```bash
cp .env.example .env
```

## 2. Настройка базы данных PostgreSQL

### Создание базы данных и пользователя:

```sql
-- Подключитесь к PostgreSQL как суперпользователь
sudo -u postgres psql

-- Создайте базу данных
CREATE DATABASE blackcoin_db;

-- Создайте пользователя
CREATE USER blackcoin_user WITH PASSWORD 'blackcoin_pass_2024';

-- Дайте права пользователю
GRANT ALL PRIVILEGES ON DATABASE blackcoin_db TO blackcoin_user;

-- Выйдите из psql
\q
```

### Создание таблиц:

```bash
python raise_database.py
```

## 3. Настройка Redis

Убедитесь, что Redis запущен:

```bash
# Проверка статуса Redis
redis-cli ping
# Должен вернуть: PONG
```

Если Redis не установлен:

```bash
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server

# CentOS/RHEL
sudo yum install redis
sudo systemctl start redis
sudo systemctl enable redis
```

## 4. Добавление администратора

После создания базы данных и таблиц:

```bash
python setup_admin.py
```

Это добавит пользователя с ID `6212101501` со статусом ADMIN.

## 5. Настройка переменных окружения

В файле `.env` уже указаны следующие настройки:

### База данных PostgreSQL:
- **Пользователь:** `blackcoin_user`
- **Пароль:** `blackcoin_pass_2024`
- **База данных:** `blackcoin_db`
- **Хост:** `localhost`
- **Порт:** `5432`

### База данных Redis:
- **Хост:** `localhost`
- **Порт:** `6379`
- **Номер БД:** `0`

### Telegram Bot:
- **Токен:** `8255662139:AAEmUeMzOJHt_xobxgsFCcAKR_O_7Zgeb6U`
- **Username:** нужно получить через Bot API или указать вручную

## 6. Получение username бота

После запуска бота, username можно получить через:
- Написать боту в Telegram
- Или использовать Bot API: `https://api.telegram.org/bot8255662139:AAEmUeMzOJHt_xobxgsFCcAKR_O_7Zgeb6U/getMe`

## 7. Запуск проекта

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск для разработки
python run_project.py

# Или через gunicorn для продакшена
gunicorn main:app -c gunicorn_config.py
```

## Важные замечания

1. **Chat IDs для уведомлений:** В `.env` указаны заглушки. После создания чатов для логов, замените на реальные ID.
2. **Username бота:** После первого запуска получите username и обновите `TELEGRAM_BOT_USERNAME` в `.env`.
3. **Безопасность:** Не коммитьте `.env` файл в git (он уже в .gitignore).

