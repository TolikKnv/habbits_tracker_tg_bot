import os

BOT_TOKEN = os.environ.get("BOT_TOKEN", "8949820977:AAF2Rim4g9zyqdrYoB54nER6uHIQS_Agxr4")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "habits.json")