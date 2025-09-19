import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    FPL_API_BASE_URL = os.getenv('FPL_API_BASE_URL', 'https://fantasy.premierleague.com/api/')
    
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    PAGE_TITLE = "FPL AI Assistant"
    PAGE_ICON = "⚽"
    LAYOUT = "wide"
    
    TOTAL_BUDGET = 1000
    SQUAD_SIZE = 15
    STARTING_XI_SIZE = 11
    
    @classmethod
    def validate(cls):
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY environment variable is required. Please add it to your .env file")
        
        return True