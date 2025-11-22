from telebot import types
from keyboards.main_keyboard import get_main_keyboard


welcome_text = (
    "👋 Привет! Я — ваш помощник в поиске фильмов.\n\n"
    "🎬 Просто введите название фильма, и я найду для вас информацию с рейтингом и описанием.\n\n"
    "⭐️ Вы также можете добавить фильмы в избранное и быстро к ним возвращаться.\n\n"
    "Начнем?"
)

def send_search_menu(bot, chat_id, message_id=None):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton('🎥 искать по названию', callback_data='search_by_name')
    btn2 = types.InlineKeyboardButton('🔎 искать через фильтр', callback_data='search_by_filter')
    btn3 = types.InlineKeyboardButton('⭐ Избранные фильмы', callback_data='show_favorites')
    markup.add(btn1, btn2, btn3)

    if message_id:
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=welcome_text,
            reply_markup=markup
        )
    else:
        bot.send_message(
            chat_id=chat_id,
            text=welcome_text,
            reply_markup=get_main_keyboard()  # Добавляем основную клавиатуру
        )


def start_command(bot):
    @bot.message_handler(commands=['start', 'help'])
    def send_welcome(message):
        markup = types.InlineKeyboardMarkup(row_width=1)
        go_buttons = types.InlineKeyboardButton('к поиску', callback_data='go_search')
        markup.add(go_buttons)
        bot.send_message(
            message.chat.id,
            welcome_text,
            reply_markup=get_main_keyboard()  # Добавляем основную клавиатуру
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'go_search')
    def handle_go_search(call):
        send_search_menu(bot, call.message.chat.id, call.message.message_id)