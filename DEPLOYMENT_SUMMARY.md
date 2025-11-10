# Сводка по настройке проекта для VPS

## ✅ Выполненные настройки

### 1. Telegram Bot
- **Токен:** `8255662139:AAEmUeMzOJHt_xobxgsFCcAKR_O_7Zgeb6U`
- **Username:** будет получен автоматически при первом запуске
- **Администратор ID:** `6212101501`

### 2. База данных PostgreSQL
- **Пользователь:** `blackcoin_user`
- **Пароль:** `blackcoin_pass_2024`
- **База данных:** `blackcoin_db`
- **Хост:** `localhost`
- **Порт:** `5432`

### 3. База данных Redis
- **Хост:** `localhost`
- **Порт:** `6379`
- **Номер БД:** `0`

### 4. Файлы созданы
- ✅ `.env` - файл с настройками (уже создан)
- ✅ `setup_admin.py` - скрипт для добавления администратора
- ✅ `SETUP_INSTRUCTIONS.md` - подробная инструкция

## 📋 Команды для настройки на VPS

### 1. Установка PostgreSQL
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 2. Создание базы данных PostgreSQL
```bash
sudo -u postgres psql
```

В psql выполните:
```sql
CREATE DATABASE blackcoin_db;
CREATE USER blackcoin_user WITH PASSWORD 'blackcoin_pass_2024';
GRANT ALL PRIVILEGES ON DATABASE blackcoin_db TO blackcoin_user;
\q
```

### 3. Установка Redis
```bash
sudo apt-get install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server
redis-cli ping  # Должен вернуть PONG
```

### 4. Установка зависимостей Python
```bash
pip install -r requirements.txt
```

### 5. Создание таблиц в базе данных
```bash
python raise_database.py
```

### 6. Добавление администратора
```bash
python setup_admin.py
```

### 7. Запуск проекта
```bash
# Для разработки
python run_project.py

# Для продакшена (через gunicorn)
gunicorn main:app -c gunicorn_config.py
```

## ⚠️ Важные замечания

1. **Chat IDs для уведомлений:** В `.env` указаны заглушки `-1001234567890`. После создания чатов для логов замените на реальные ID.

2. **Username бота:** После первого запуска получите username через:
   - Написать боту в Telegram
   - Или API: `https://api.telegram.org/bot8255662139:AAEmUeMzOJHt_xobxgsFCcAKR_O_7Zgeb6U/getMe`
   - Затем обновите `TELEGRAM_BOT_USERNAME` в `.env`

3. **Безопасность:**
   - Файл `.env` уже в `.gitignore`
   - Рекомендуется изменить пароли БД на более сложные
   - Настроить firewall для защиты портов

4. **Проверка работы:**
   - После запуска проверьте логи
   - Напишите боту в Telegram
   - Проверьте доступ к админ-панели (ID: 6212101501)

## 📊 Данные для подключения к БД

**PostgreSQL:**
- Host: `localhost`
- Port: `5432`
- Database: `blackcoin_db`
- User: `blackcoin_user`
- Password: `blackcoin_pass_2024`

**Redis:**
- Host: `localhost`
- Port: `6379`
- DB Number: `0`

## ✅ Проект готов к выпуску!

Все настройки выполнены. Можно загружать на VPS.

