from datetime import date, timedelta
from bot.keyboards import (
    get_main_menu, get_habits_menu, get_habit_action_menu,
    get_day_view_menu, get_history_menu, format_date_ru
)

def register_handlers(bot, habit_manager):

    # /start
    @bot.message_handler(commands=['start'])
    def handle_start(message):
        bot.send_message(
            message.chat.id,
            "👋 Добро пожаловать в Трекер Привычек!\nВыберите действие:",
            reply_markup=get_main_menu()
        )

    #Главное меню
    @bot.callback_query_handler(func=lambda c: c.data == "main_menu")
    def handle_main_menu(call):
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Главное меню:",
            reply_markup=get_main_menu()
        )

    #Заглушка для нажимаемых, но не активных кнопок
    @bot.callback_query_handler(func=lambda c: c.data == "noop")
    def handle_noop(call):
        bot.answer_callback_query(call.id)

    # Просмотр дня
    @bot.callback_query_handler(func=lambda c: c.data.startswith("day_view:"))
    def handle_day_view(call):
        offset = int(call.data.split(":")[1])
        user_id = call.from_user.id
        habits = habit_manager.get_habits(user_id)
        markup, target = get_day_view_menu(habits, offset, habit_manager, user_id)

        if not habits:
            text = f"📅 {format_date_ru(target)}\n\nПривычек пока нет. Добавьте первую!"
        else:
            text = f"📅 {format_date_ru(target)}\n\nНажмите на привычку чтобы отметить / снять отметку:"

        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=markup
        )

    #Отметить привычку за конкретный день
    @bot.callback_query_handler(func=lambda c: c.data.startswith("day_mark:"))
    def handle_day_mark(call):
        _, habit_id, offset_str = call.data.split(":")
        offset = int(offset_str)
        user_id = call.from_user.id
        target = (date.today() + timedelta(days=offset)).isoformat()

        habit_manager.mark_done(user_id, habit_id, for_date=target)
        bot.answer_callback_query(call.id, "✅ Отмечено!")

        # Обновляем экран дня
        habits = habit_manager.get_habits(user_id)
        markup, tdate = get_day_view_menu(habits, offset, habit_manager, user_id)
        bot.edit_message_reply_markup(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            reply_markup=markup
        )

    #Снять отметку за конкретный день
    @bot.callback_query_handler(func=lambda c: c.data.startswith("day_unmark:"))
    def handle_day_unmark(call):
        _, habit_id, offset_str = call.data.split(":")
        offset = int(offset_str)
        user_id = call.from_user.id
        target = (date.today() + timedelta(days=offset)).isoformat()

        habit_manager.unmark_done(user_id, habit_id, for_date=target)
        bot.answer_callback_query(call.id, "❌ Отметка снята")

        habits = habit_manager.get_habits(user_id)
        markup, _ = get_day_view_menu(habits, offset, habit_manager, user_id)
        bot.edit_message_reply_markup(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            reply_markup=markup
        )

    #Список всех привычек
    @bot.callback_query_handler(func=lambda c: c.data == "list_habits")
    def handle_list_habits(call):
        user_id = call.from_user.id
        habits = habit_manager.get_habits(user_id)
        text = "Ваши привычки:" if habits else "У вас пока нет привычек. Создайте первую!"
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=get_habits_menu(habits)
        )

    #Добавить привычку
    @bot.callback_query_handler(func=lambda c: c.data == "add_habit")
    def handle_add_habit_prompt(call):
        from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
        cancel_markup = InlineKeyboardMarkup()
        cancel_markup.row(InlineKeyboardButton("❌ Отмена", callback_data="cancel_add_habit"))
        msg = bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Введите название новой привычки:",
            reply_markup=cancel_markup
        )
        bot.register_next_step_handler(msg, process_add_habit)

    @bot.callback_query_handler(func=lambda c: c.data == "cancel_add_habit")
    def handle_cancel_add_habit(call):
        bot.clear_step_handler_by_chat_id(call.message.chat.id)
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Главное меню:",
            reply_markup=get_main_menu()
        )

    def process_add_habit(message):
        habit_name = message.text.strip()
        if not habit_name:
            bot.send_message(message.chat.id, "Название не может быть пустым.", reply_markup=get_main_menu())
            return
        user_id = message.from_user.id
        habit_manager.add_habit(user_id, habit_name)
        bot.send_message(
            message.chat.id,
            f"✅ Привычка «{habit_name}» добавлена!",
            reply_markup=get_main_menu()
        )

    #Просмотр одной привычки
    @bot.callback_query_handler(func=lambda c: c.data.startswith("view:"))
    def handle_view_habit(call):
        habit_id = call.data[len("view:"):]
        user_id = call.from_user.id
        habits = habit_manager.get_habits(user_id)
        if habit_id not in habits:
            bot.answer_callback_query(call.id, "Привычка не найдена")
            return
        name = habits[habit_id]["name"]
        total, streak = habit_manager.get_statistics(user_id, habit_id)
        today_done = habit_manager.is_done_on(user_id, habit_id, date.today().isoformat())
        status = "✅ сегодня выполнена" if today_done else "❌ сегодня не выполнена"
        text = (
            f"📌 {name}\n\n"
            f"Статус: {status}\n"
            f"Всего выполнений: {total}\n"
            f"Серия: {streak} дн. подряд"
        )
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=get_habit_action_menu(habit_id)
        )

    # Отметить выполнение (из карточки привычки)
    @bot.callback_query_handler(func=lambda c: c.data.startswith("done:"))
    def handle_mark_done(call):
        habit_id = call.data[len("done:"):]
        user_id = call.from_user.id
        success = habit_manager.mark_done(user_id, habit_id)
        if success:
            bot.answer_callback_query(call.id, "✅ Отмечено!", show_alert=True)
            # Обновляем карточку
            habits = habit_manager.get_habits(user_id)
            if habit_id in habits:
                name = habits[habit_id]["name"]
                total, streak = habit_manager.get_statistics(user_id, habit_id)
                text = (
                    f"📌 {name}\n\n"
                    f"Статус: ✅ сегодня выполнена\n"
                    f"Всего выполнений: {total}\n"
                    f"Серия: {streak} дн. подряд"
                )
                bot.edit_message_text(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=text,
                    reply_markup=get_habit_action_menu(habit_id)
                )
        else:
            bot.answer_callback_query(call.id, "Уже выполнено сегодня!", show_alert=True)

    # Статистика
    @bot.callback_query_handler(func=lambda c: c.data.startswith("stats:"))
    def handle_stats(call):
        habit_id = call.data[len("stats:"):]
        user_id = call.from_user.id
        habits = habit_manager.get_habits(user_id)
        if habit_id not in habits:
            bot.answer_callback_query(call.id, "Привычка не найдена")
            return
        total, streak = habit_manager.get_statistics(user_id, habit_id)
        name = habits[habit_id]["name"]
        history = habit_manager.get_history(user_id, habit_id)

        last_30 = [(date.today() - timedelta(days=i)).isoformat() for i in range(30)]
        done_30 = sum(1 for d in last_30 if d in history)
        pct = int(done_30 / 30 * 100)

        text = (
            f"📊 Статистика: {name}\n\n"
            f"Всего выполнений: {total}\n"
            f"Серия подряд: {streak} дн.\n"
            f"За последние 30 дней: {done_30}/30 ({pct}%)\n\n"
        )

        text += "Последние 14 дней:\n"
        row = ""
        for i in range(13, -1, -1):
            d = (date.today() - timedelta(days=i)).isoformat()
            row += "🟩" if d in history else "⬜"
        text += row

        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=get_habit_action_menu(habit_id)
        )

    #История
    @bot.callback_query_handler(func=lambda c: c.data.startswith("history:"))
    def handle_history(call):
        habit_id = call.data[len("history:"):]
        user_id = call.from_user.id
        habits = habit_manager.get_habits(user_id)
        if habit_id not in habits:
            bot.answer_callback_query(call.id, "Привычка не найдена")
            return
        history = habit_manager.get_history(user_id, habit_id)
        name = habits[habit_id]["name"]
        text = f"📆 История: {name}\n\n"
        if not history:
            text += "Ещё нет выполнений."
        else:
            text += "Последние 10 выполнений:"
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=get_history_menu(habit_id, history)
        )

    #Удалить привычку
    @bot.callback_query_handler(func=lambda c: c.data.startswith("delete:"))
    def handle_delete(call):
        habit_id = call.data[len("delete:"):]
        user_id = call.from_user.id
        habit_manager.delete_habit(user_id, habit_id)
        bot.answer_callback_query(call.id, "🗑 Привычка удалена", show_alert=True)
        habits = habit_manager.get_habits(user_id)
        text = "Ваши привычки:" if habits else "У вас пока нет привычек. Создайте первую!"
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=get_habits_menu(habits)
        )