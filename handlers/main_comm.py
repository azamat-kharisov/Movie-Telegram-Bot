from handlers.start_comm import start_command
from handlers.filter_comm import get_filters_keyboards
from handlers.search_by_filter_comm import search_by_filter_comm
from handlers.info_film_comm import search_by_ID_film
from handlers.favorites_comm import favorites_commands
from handlers.search_by_title_comm import search_by_title_comm
from handlers.history_comm import history_commands  # ДОБАВЛЯЕМ

def register_all_handlers(bot):
    start_command(bot)
    get_filters_keyboards(bot)
    search_by_filter_comm(bot)
    search_by_ID_film(bot)
    favorites_commands(bot)
    search_by_title_comm(bot)
    history_commands(bot)