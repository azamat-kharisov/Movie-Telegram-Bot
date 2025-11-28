import sqlite3
import os
from datetime import datetime
from config import Config

def init_history_db():
    """Инициализация таблицы истории команд"""
    db_path = Config.DB_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS command_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            command_text TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Создаем индекс для быстрого поиска по пользователю
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_user_time 
        ON command_history(user_id, timestamp DESC)
    ''')

    conn.commit()
    conn.close()

def save_command_to_history(user_id, command_text):
    """Сохранение команды в историю"""
    conn = sqlite3.connect(Config.DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO command_history (user_id, command_text)
        VALUES (?, ?)
    ''', (user_id, command_text))

    conn.commit()
    conn.close()

def get_user_command_history(user_id, limit=10):
    """Получение истории команд пользователя"""
    conn = sqlite3.connect(Config.DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT command_text, timestamp 
        FROM command_history 
        WHERE user_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (user_id, limit))

    history = cursor.fetchall()
    conn.close()
    return history