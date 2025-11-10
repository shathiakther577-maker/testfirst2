"""
Скрипт для добавления администратора в базу данных
Запустить после создания базы данных: python setup_admin.py
"""
import traceback
from databases.postgresql import get_postgresql_connection
from schemas.users import UserStatus

# ID администратора
ADMIN_ID = 6212101501

def setup_admin():
    """Добавляет администратора в базу данных"""
    try:
        psql_connection, psql_cursor = get_postgresql_connection()
        
        # Проверяем, существует ли пользователь
        psql_cursor.execute("SELECT user_id, status FROM users WHERE user_id = %s", (ADMIN_ID,))
        user = psql_cursor.fetchone()
        
        if user:
            # Обновляем статус на ADMIN
            psql_cursor.execute("""
                UPDATE users 
                SET status = %s 
                WHERE user_id = %s
            """, (UserStatus.ADMIN.value, ADMIN_ID))
            print(f"✅ Статус пользователя {ADMIN_ID} обновлен на ADMIN")
        else:
            # Создаем нового пользователя с статусом ADMIN
            psql_cursor.execute("""
                INSERT INTO users (user_id, full_name, status)
                VALUES (%s, %s, %s)
                ON CONFLICT (user_id) DO UPDATE SET status = %s
            """, (ADMIN_ID, "Администратор", UserStatus.ADMIN.value, UserStatus.ADMIN.value))
            print(f"✅ Пользователь {ADMIN_ID} создан со статусом ADMIN")
        
        psql_connection.commit()
        print("✅ Администратор успешно настроен!")
        
    except Exception as e:
        traceback.print_exc()
        print(f"❌ Ошибка при настройке администратора: {e}")
    finally:
        if 'psql_cursor' in locals():
            psql_cursor.close()
        if 'psql_connection' in locals():
            psql_connection.close()

if __name__ == "__main__":
    setup_admin()

