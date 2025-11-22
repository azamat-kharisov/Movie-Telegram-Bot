from commands.start_comm import start_command
from commands.filter_comm import get_filters_keyboards
from commands.search_by_filter_comm import search_by_filter_comm
from commands.info_film_comm import search_by_ID_film
from commands.favorites_comm import favorites_commands
from commands.search_by_title_comm import search_by_title_comm





def register_all_handlers(bot):
    start_command(bot)
    get_filters_keyboards(bot)
    search_by_filter_comm(bot)
    search_by_ID_film(bot)
    favorites_commands(bot)
    search_by_title_comm(bot)



