import sqlite3
from API.api_client import ApiClient

api = ApiClient()

def start_genres_table():
    conn = sqlite3.connect('movies.db')
    cursor = conn.cursor()

    # Создаем таблицу жанров, если ее нет
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS genres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')

    conn.commit()

    # Получаем данные с API
    genres_list = api.get_possible_values('genres.name')

    if genres_list and isinstance(genres_list, list):
        genres_data = [(genre['name'],) for genre in genres_list if 'name' in genre]
        cursor.executemany('INSERT OR IGNORE INTO genres (name) VALUES (?)', genres_data)
    else:
        print("Не удалось получить жанры с API")

    conn.commit()

    # Проверяем, что данные действительно вставились
    cursor.execute('SELECT COUNT(*) FROM genres')
    genres_count = cursor.fetchone()[0]


    conn.close()

def get_genres_list():
    """Возвращает список жанров из базы данных"""
    conn = sqlite3.connect('movies.db')
    cursor = conn.cursor()
    cursor.execute('SELECT name FROM genres ORDER BY name')
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

