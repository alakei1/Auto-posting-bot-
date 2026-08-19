import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    #Телеграм настройки
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    CANNEL_ID = os.getenv("CANNEL_ID")
    ADMIN_IDS = [int(id) for id in os.getenv("ADMIN_IDS","").split(",") if id]

    #DeepSeek
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")


    MORNING_POST_TIME = os.getenv("MORNING_POST_TIME", "09:00")
    DAY_POST_TIME = os.getenv("DAY_POST_TIME", "14:00")
    EVENING_POST_TIME = os.getenv("EVENING_POST_TIME", "19:00")


    AUTO_TOPICS = [t.strip() for t in os.getenv("AUTO_TOPICS", "").split(",") if t.strip()]




config = Config()