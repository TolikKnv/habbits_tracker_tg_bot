import uuid
from datetime import date, timedelta

class HabitManager:
    def __init__(self, storage):
        self.storage = storage

    def _get_user_data(self, user_id):
        data = self.storage.load()
        user_id_str = str(user_id)
        if user_id_str not in data:
            data[user_id_str] = {}
        return data, user_id_str

    def add_habit(self, user_id, name, category="Общее"):
        data, uid = self._get_user_data(user_id)
        habit_id = str(uuid.uuid4())
        data[uid][habit_id] = {
            "name": name,
            "category": category,
            "history": []
        }
        self.storage.save(data)
        return habit_id

    def delete_habit(self, user_id, habit_id):
        data, uid = self._get_user_data(user_id)
        if habit_id in data[uid]:
            del data[uid][habit_id]
            self.storage.save(data)

    def get_habits(self, user_id):
        data, uid = self._get_user_data(user_id)
        return data[uid]

    def mark_done(self, user_id, habit_id, for_date=None):
        data, uid = self._get_user_data(user_id)
        if habit_id not in data[uid]:
            return False
        target = for_date or date.today().isoformat()
        if target not in data[uid][habit_id]["history"]:
            data[uid][habit_id]["history"].append(target)
            data[uid][habit_id]["history"].sort()
            self.storage.save(data)
            return True
        return False

    def unmark_done(self, user_id, habit_id, for_date=None):
        data, uid = self._get_user_data(user_id)
        if habit_id not in data[uid]:
            return False
        target = for_date or date.today().isoformat()
        if target in data[uid][habit_id]["history"]:
            data[uid][habit_id]["history"].remove(target)
            self.storage.save(data)
            return True
        return False

    def is_done_on(self, user_id, habit_id, for_date):
        data, uid = self._get_user_data(user_id)
        if habit_id not in data[uid]:
            return False
        return for_date in data[uid][habit_id]["history"]

    def get_history(self, user_id, habit_id):
        data, uid = self._get_user_data(user_id)
        if habit_id not in data[uid]:
            return []
        return sorted(data[uid][habit_id]["history"])

    def get_statistics(self, user_id, habit_id):
        data, uid = self._get_user_data(user_id)
        if habit_id not in data[uid]:
            return 0, 0
        history = set(data[uid][habit_id]["history"])
        total = len(history)
        if total == 0:
            return 0, 0

        streak = 0
        today = date.today()
        if today.isoformat() in history:
            streak += 1
            current_date = today - timedelta(days=1)
        elif (today - timedelta(days=1)).isoformat() in history:
            current_date = today - timedelta(days=1)
        else:
            return total, 0
        while current_date.isoformat() in history:
            streak += 1
            current_date -= timedelta(days=1)
        return total, streak