from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import date, timedelta

WEEKDAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
MONTHS_RU = [
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
]


def format_date_ru(d: date) -> str:
    return f"{d.day} {MONTHS_RU[d.month - 1]}, {WEEKDAYS_RU[d.weekday()]}"


def get_main_menu():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("📅 Сегодня", callback_data="day_view:0"))
    markup.row(InlineKeyboardButton("➕ Добавить привычку", callback_data="add_habit"))
    markup.row(InlineKeyboardButton("📋 Все привычки", callback_data="list_habits"))
    return markup


def get_habits_menu(habits):
    markup = InlineKeyboardMarkup()
    for habit_id, habit_data in habits.items():
        name = habit_data.get("name", "Неизвестно")
        markup.row(InlineKeyboardButton(name, callback_data=f"view:{habit_id}"))
    markup.row(InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu"))
    return markup


def get_habit_action_menu(habit_id):
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("✅ Отметить сегодня", callback_data=f"done:{habit_id}")
    )
    markup.row(InlineKeyboardButton("📊 Статистика", callback_data=f"stats:{habit_id}"))
    markup.row(InlineKeyboardButton("📆 История", callback_data=f"history:{habit_id}"))
    markup.row(InlineKeyboardButton("🗑 Удалить", callback_data=f"delete:{habit_id}"))
    markup.row(InlineKeyboardButton("🔙 Все привычки", callback_data="list_habits"))
    return markup


def get_day_view_menu(habits, offset: int, habit_manager, user_id):
    """
    offset — сколько дней назад от сегодня (0 = сегодня, -1 = вчера, ...)
    """
    target = date.today() + timedelta(days=offset)
    target_str = target.isoformat()

    markup = InlineKeyboardMarkup()

    # Навигация по дням
    prev_offset = offset - 1
    next_offset = offset + 1
    nav_row = []
    nav_row.append(InlineKeyboardButton("◀️", callback_data=f"day_view:{prev_offset}"))
    nav_row.append(InlineKeyboardButton(format_date_ru(target), callback_data="noop"))
    # Не даём листать вперёд дальше сегодня
    if next_offset <= 0:
        nav_row.append(
            InlineKeyboardButton("▶️", callback_data=f"day_view:{next_offset}")
        )
    else:
        nav_row.append(InlineKeyboardButton("—", callback_data="noop"))
    markup.row(*nav_row)

    # Привычки за этот день
    for habit_id, habit_data in habits.items():
        done = target_str in habit_data.get("history", [])
        icon = "✅" if done else "❌"
        name = habit_data.get("name", "?")
        action = (
            f"day_unmark:{habit_id}:{offset}"
            if done
            else f"day_mark:{habit_id}:{offset}"
        )
        markup.row(InlineKeyboardButton(f"{icon} {name}", callback_data=action))

    markup.row(InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu"))
    return markup, target


def get_history_menu(habit_id, history: list):
    markup = InlineKeyboardMarkup()
    # Последние 10 записей, от новых к старым
    recent = sorted(history, reverse=True)[:10]
    for d in recent:
        try:
            parsed = date.fromisoformat(d)
            label = format_date_ru(parsed)
        except Exception:
            label = d
        markup.row(InlineKeyboardButton(f"✅ {label}", callback_data="noop"))
    markup.row(InlineKeyboardButton("🔙 К привычке", callback_data=f"view:{habit_id}"))
    return markup
