import telebot
from handlers.main_comm import register_all_handlers
from database.genres_and_countries_tables import start_genres_table
from database.favorites_db import init_db
from database.history_db import init_history_db  # ДОБАВЛЯЕМ
from config import Config

bot = telebot.TeleBot(Config.BOT_TOKEN)

def main():
    start_genres_table()
    init_db()
    init_history_db()  # ДОБАВЛЯЕМ
    register_all_handlers(bot)
    bot.infinity_polling()

if __name__ == "__main__":
    main()