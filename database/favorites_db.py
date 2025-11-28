import sqlite3
import os
from config import Config

def init_db():
    """Инициализация базы данных"""
    db_path = Config.DB_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Создаем таблицу для избранных фильмов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            movie_id INTEGER NOT NULL,
            movie_title TEXT NOT NULL,
            movie_year INTEGER,
            movie_rating REAL,
            added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, movie_id)
        )
    ''')

    conn.commit()
    conn.close()

def add_to_favorites(user_id, movie_id, movie_data):
    """Добавление фильма в избранное"""
    conn = sqlite3.connect(Config.DB_PATH)
    cursor = conn.cursor()

    try:
        # Определяем название фильма: сначала name, потом alternativeName
        movie_title = movie_data.get('name') or movie_data.get('alternativeName', 'Неизвестно')
        movie_year = movie_data.get('year')
        movie_rating = movie_data.get('rating', {}).get('kp')

        print(f"DB DEBUG: Добавление - user_id: {user_id}, movie_id: {movie_id}, title: {movie_title}")

        cursor.execute('''
            INSERT OR IGNORE INTO favorites 
            (user_id, movie_id, movie_title, movie_year, movie_rating)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, movie_id, movie_title, movie_year, movie_rating))

        changes = conn.total_changes
        conn.commit()

        print(f"DB DEBUG: Изменений в БД: {changes}")

        return changes > 0

    except Exception as e:
        print(f"DB DEBUG: Ошибка при добавлении в БД: {e}")
        return False
    finally:
        conn.close()


def remove_from_favorites(user_id, movie_id):
    """Удаление фильма из избранного"""
    conn = sqlite3.connect("database/favorites.db")
    cursor = conn.cursor()

    cursor.execute('''
        DELETE FROM favorites 
        WHERE user_id = ? AND movie_id = ?
    ''', (user_id, movie_id))

    conn.commit()
    conn.close()


def get_user_favorites(user_id):
    """Получение списка избранных фильмов пользователя"""
    conn = sqlite3.connect("database/favorites.db")
    cursor = conn.cursor()

    try:
        print(f"DB DEBUG: Получение избранных для user_id: {user_id}")

        cursor.execute('''
            SELECT movie_id, movie_title, movie_year, movie_rating 
            FROM favorites 
            WHERE user_id = ? 
            ORDER BY added_date DESC
        ''', (user_id,))

        favorites = cursor.fetchall()
        print(f"DB DEBUG: Найдено записей: {len(favorites)}")

        return favorites
    except Exception as e:
        print(f"DB DEBUG: Ошибка при получении избранных: {e}")
        return []
    finally:
        conn.close()


def is_movie_in_favorites(user_id, movie_id):
    """Проверка, есть ли фильм в избранном у пользователя"""
    conn = sqlite3.connect("database/favorites.db")
    cursor = conn.cursor()

    cursor.execute('''
        SELECT 1 FROM favorites 
        WHERE user_id = ? AND movie_id = ?
    ''', (user_id, movie_id))

    result = cursor.fetchone() is not None
    conn.close()

    return result