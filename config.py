import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Telegram Bot
    BOT_TOKEN = os.getenv('BOT_TOKEN')

    # API Configuration
    API_TOKEN = os.getenv('API_TOKEN')
    API_BASE_URL = "https://api.poiskkino.dev/v1.4"

    # Database
    DB_PATH = "database/favorites.db"
    MOVIES_DB_PATH = "movies.db"

    # Default filter values
    DEFAULT_FILTERS = {
        'rating_min': 0,
        'rating_max': 10,
        'year_min': 1950,
        'year_max': 2026,
        'genre': 'боевик',
        'country': 'США'
    }

    # Search settings
    SEARCH_LIMIT = 15
    DEFAULT_PAGE = 1