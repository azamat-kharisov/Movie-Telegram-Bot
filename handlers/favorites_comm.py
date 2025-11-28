from telebot import types
import threading
import time
import telebot
from database.favorites_db import add_to_favorites, is_movie_in_favorites, remove_from_favorites, get_user_favorites
from API.api_client import ApiClient
from keyboards.main_keyboard import get_main_keyboard
from states import set_previous_screen  # ДОБАВЛЯЕМ ИМПОРТ
from database.history_db import save_command_to_history

def delete_after_delay(bot, chat_id, message_id, delay=2):
    """Удаляет сообщение через указанное количество секунд"""

    def delete_message():
        time.sleep(delay)
        try:
            bot.delete_message(chat_id, message_id)
        except:
            pass

    thread = threading.Thread(target=delete_message)
    thread.daemon = True
    thread.start()


def favorites_commands(bot):
    @bot.callback_query_handler(func=lambda call: call.data.startswith('add_favorite_'))
    def add_favorite_handler(call):
        try:
            user_id = call.from_user.id
            movie_id = call.data.split('_')[2]

            print(f"DEBUG: Добавление в избранное - user_id: {user_id}, movie_id: {movie_id}")

            # Получаем информацию о фильме для добавления в БД
            api = ApiClient()
            movie = api.get_movie_by_id(movie_id)

            if movie:
                # Передаем весь объект movie в функцию добавления
                success = add_to_favorites(user_id, movie_id, movie)

                if success:
                    print(f"DEBUG: Фильм {movie_id} успешно добавлен для пользователя {user_id}")
                    # Отправляем временное сообщение об успехе
                    sent_message = bot.send_message(
                        chat_id=call.message.chat.id,
                        text="✅ Фильм добавлен в избранное"
                    )
                    delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)
                else:
                    print(f"DEBUG: Фильм {movie_id} уже в избранном у пользователя {user_id}")
                    # Отправляем временное сообщение о том, что фильм уже в избранном
                    sent_message = bot.send_message(
                        chat_id=call.message.chat.id,
                        text="❌ Фильм уже в избранном"
                    )
                    delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)
            else:
                print(f"DEBUG: Ошибка загрузки фильма {movie_id}")
                # Отправляем временное сообщение об ошибке
                sent_message = bot.send_message(
                    chat_id=call.message.chat.id,
                    text="❌ Ошибка загрузки данных фильма"
                )
                delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)
        except Exception as e:
            print(f"Ошибка в add_favorite_handler: {e}")
            # Отправляем временное сообщение об ошибке
            sent_message = bot.send_message(
                chat_id=call.message.chat.id,
                text="❌ Ошибка при добавлении в избранное"
            )
            delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)

    @bot.callback_query_handler(func=lambda call: call.data.startswith('remove_favorite_'))
    def remove_favorite_handler(call):
        try:
            user_id = call.from_user.id
            movie_id = call.data.split('_')[2]

            print(f"DEBUG: Удаление из избранного - user_id: {user_id}, movie_id: {movie_id}")

            remove_from_favorites(user_id, movie_id)

            # Отправляем временное сообщение об успехе
            sent_message = bot.send_message(
                chat_id=call.message.chat.id,
                text="✅ Фильм удален из избранного"
            )
            delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)
        except Exception as e:
            print(f"Ошибка в remove_favorite_handler: {e}")
            # Отправляем временное сообщение об ошибке
            sent_message = bot.send_message(
                chat_id=call.message.chat.id,
                text="❌ Ошибка при удалении из избранного"
            )
            delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)

    @bot.callback_query_handler(func=lambda call: call.data == 'show_favorites')
    def show_favorites_handler(call):
        try:
            user_id = call.from_user.id

            # СОХРАНЯЕМ КОМАНДУ В ИСТОРИЮ
            save_command_to_history(user_id, '⭐ Просмотр избранных')


            print(f"DEBUG: Показ избранных для пользователя: {user_id}")

            # Устанавливаем, что мы находимся в избранном
            set_previous_screen(user_id, "favorites")

            favorites = get_user_favorites(user_id)
            print(f"DEBUG: Найдено избранных: {favorites}")

            if not favorites:
                print(f"DEBUG: Список избранных пуст для пользователя {user_id}")
                # Отправляем сообщение о пустом списке и удаляем через 2 секунды
                sent_message = bot.send_message(
                    chat_id=call.message.chat.id,
                    text="📝 Ваш список избранных фильмов пуст",
                    parse_mode='Markdown'
                )
                delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)
                return

            keyboard = types.InlineKeyboardMarkup(row_width=1)

            for movie_id, title, year, rating in favorites:
                # Убедимся, что title не None
                display_title = title if title else "Неизвестное название"
                year_text = f" ({year})" if year else ""
                rating_text = f" ⭐{rating}" if rating else ""
                button_text = f"{display_title}{year_text}{rating_text}"

                # Обрезаем текст если слишком длинный
                if len(button_text) > 50:
                    button_text = button_text[:47] + "..."

                keyboard.add(types.InlineKeyboardButton(
                    text=button_text,
                    callback_data=f"movie_{movie_id}"
                ))

            keyboard.add(types.InlineKeyboardButton(
                text="❌ Очистить избранное",
                callback_data="clear_favorites"
            ))

            # Удаляем предыдущее сообщение с избранным (если есть)
            try:
                bot.delete_message(call.message.chat.id, call.message.message_id)
            except:
                pass

            bot.send_message(
                chat_id=call.message.chat.id,
                text="⭐ *Ваши избранные фильмы:*",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        except Exception as e:
            print(f"Ошибка в show_favorites_handler: {e}")
            # Отправляем временное сообщение об ошибке
            sent_message = bot.send_message(
                chat_id=call.message.chat.id,
                text="❌ Ошибка загрузки избранного"
            )
            delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)

    @bot.callback_query_handler(func=lambda call: call.data == 'clear_favorites')
    def clear_favorites_handler(call):
        try:
            import sqlite3

            user_id = call.from_user.id
            conn = sqlite3.connect("database/favorites.db")
            cursor = conn.cursor()

            cursor.execute('DELETE FROM favorites WHERE user_id = ?', (user_id,))
            conn.commit()
            conn.close()

            # Отправляем временное сообщение об успехе
            sent_message = bot.send_message(
                chat_id=call.message.chat.id,
                text="✅ Список избранного очищен"
            )
            delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)

            # Удаляем сообщение с кнопками избранного
            try:
                bot.delete_message(call.message.chat.id, call.message.message_id)
            except:
                pass

        except Exception as e:
            print(f"Ошибка в clear_favorites_handler: {e}")
            # Отправляем временное сообщение об ошибке
            sent_message = bot.send_message(
                chat_id=call.message.chat.id,
                text="❌ Ошибка при очистке избранного"
            )
            delete_after_delay(bot, call.message.chat.id, sent_message.message_id, 2)

    @bot.message_handler(func=lambda message: message.text == '⭐ Избранные фильмы')
    def show_favorites_message(message):
        # СОХРАНЯЕМ КОМАНДУ В ИСТОРИЮ
        save_command_to_history(message.from_user.id, message.text)

        # Создаем fake call для использования существующего обработчика
        class FakeCall:
            def __init__(self, message):
                self.from_user = message.from_user
                self.message = message
                self.data = 'show_favorites'
                self.id = 1

        fake_call = FakeCall(message)
        show_favorites_handler(fake_call)