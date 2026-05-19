import telebot
from config import BOT_TOKEN, DATA_FILE
from core.storage import Storage
from core.habit_manager import HabitManager
from bot.handlers import register_handlers

def main():
    bot = telebot.TeleBot(BOT_TOKEN)
    storage = Storage(DATA_FILE)
    habit_manager = HabitManager(storage)

    register_handlers(bot, habit_manager)

    bot.polling(none_stop=True)

if __name__ == "__main__":
    main()