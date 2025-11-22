import telebot
from dotenv import load_dotenv
import os
from commands.main_comm import register_all_handlers
from database.genres_and_countries_tables import start_genres_table
from database.favorites_db import init_db  # Добавляем импорт

load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')
bot = telebot.TeleBot(BOT_TOKEN)


def main():
    start_genres_table()
    init_db()

    register_all_handlers(bot)

    bot.infinity_polling()


if __name__ == "__main__":
    main()