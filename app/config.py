import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv('BOT_TOKEN', '')
    database_path: str = os.getenv('DATABASE_PATH', 'data/content_bot.db')
    max_text_length: int = int(os.getenv('MAX_TEXT_LENGTH', '4000'))
    top_keywords_limit: int = int(os.getenv('TOP_KEYWORDS_LIMIT', '10'))

settings = Settings()
