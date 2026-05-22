import telebot
from telebot import types
from db_handler import init_db, add_record, get_history, clear_data, get_conn
from analyzer import get_period_stats, get_insights  # ← вернул get_insights

BOT_TOKEN = "8702565439:AAFL99e5MHl7_5JoG8mLzBEqytDfTsXsBRI"
bot = telebot.TeleBot(BOT_TOKEN)

user_states = {}

main_menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
main_menu.add(types.KeyboardButton("Записать день"), types.KeyboardButton("Статистика"))
main_menu.add(types.KeyboardButton("История"), types.KeyboardButton("Помощь"))
main_menu.add(types.KeyboardButton("Настройки"), types.KeyboardButton("Очистить"))

stats_menu = types.InlineKeyboardMarkup()
stats_menu.add(types.InlineKeyboardButton(text="За неделю", callback_data="stats_7"))
stats_menu.add(types.InlineKeyboardButton(text="За месяц", callback_data="stats_30"))
stats_menu.add(types.InlineKeyboardButton(text="Инсайты", callback_data="insights"))  # ← вернул

mood_kb = types.InlineKeyboardMarkup()
mood_kb.add(types.InlineKeyboardButton("1 😞", callback_data="m_1"),
            types.InlineKeyboardButton("2 😐", callback_data="m_2"),
            types.InlineKeyboardButton("3 🙂", callback_data="m_3"))
mood_kb.add(types.InlineKeyboardButton("4 😊", callback_data="m_4"),
            types.InlineKeyboardButton("5 🤩", callback_data="m_5"))

def init_state(uid):
    user_states[uid] = {"step": "mood", "temp": {"mood": 0, "work": 0, "sleep": 0, "comment": ""}}

@bot.message_handler(commands=['start'])
def start(message):
    init_db()
    init_state(message.chat.id)
    bot.send_message(message.chat.id, "Привет! Я твой трекер настроения и продуктивности.\nВыбери действие:", reply_markup=main_menu)
    del user_states[message.chat.id]

@bot.message_handler(commands=['help'])
def help_cmd(message):
    text = ("СПРАВКА:\n"
            "Записать день — пошаговый ввод данных.\n"
            "Статистика — средние значения за неделю/месяц.\n"
            "Инсайты — персональные советы и дуа по твоим данным.\n"
            "История — последние 7 записей.\n"
            "Настройки — время напоминаний.\n"
            "Очистить — удалить все твои данные.\n"
            "/start — главное меню.")
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "Записать день")
def start_add(message):
    init_state(message.chat.id)
    bot.send_message(message.chat.id, "Оцени настроение (1–5):", reply_markup=mood_kb)

@bot.message_handler(func=lambda m: m.text == "Статистика")
def show_stats_menu(message):
    bot.send_message(message.chat.id, "Что хочешь узнать?", reply_markup=stats_menu)

@bot.message_handler(func=lambda m: m.text == "История")
def show_history(message):
    rows = get_history(message.chat.id)
    if not rows:
        bot.send_message(message.chat.id, "Пока нет записей.")
        return
    out = "Твоя история (последние записи):\n"
    for r in rows:
        comment_text = r['comment'] if r['comment'] else '-'
        out += f"{r['date']} | Настроение: {r['mood']} | Работа: {r['work_hours']}ч | Сон: {r['sleep_hours']}ч\n{comment_text}\n"
    bot.send_message(message.chat.id, out)

@bot.message_handler(func=lambda m: m.text == "Помощь")
def help_button(message):
    text = ("СПРАВКА:\n"
            "Записать день — пошаговый ввод данных.\n"
            "Статистика — средние значения за неделю/месяц.\n"
            "Инсайты — персональные советы и дуа по твоим данным.\n"
            "История — последние 7 записей.\n"
            "Настройки — время напоминаний.\n"
            "Очистить — удалить все твои данные.\n"
            "/start — главное меню.")
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "Очистить")
def ask_clear(message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(types.KeyboardButton("Да, удалить"), types.KeyboardButton("Нет, отмена"))
    bot.send_message(message.chat.id, "Удалить ВСЕ твои данные? Это действие нельзя отменить.", reply_markup=kb)

@bot.message_handler(func=lambda m: m.text in ["Да, удалить", "Нет, отмена"])
def confirm_clear(message):
    if message.text == "Да, удалить":
        clear_data(message.chat.id)
        bot.send_message(message.chat.id, "Данные очищены.", reply_markup=main_menu)
    else:
        bot.send_message(message.chat.id, "Отмена.", reply_markup=main_menu)

@bot.message_handler(func=lambda m: m.text == "Настройки")
def settings_msg(message):
    bot.send_message(message.chat.id, "Напиши час (0-23), когда хочешь получать напоминание.", reply_markup=main_menu)
    user_states[message.chat.id] = {"step": "settings_reminder", "temp": {}}

@bot.callback_query_handler(func=lambda c: c.data.startswith("stats_"))
def show_stats(call):
    uid = call.message.chat.id
    days = int(call.data.split("_")[1])
    avg = get_period_stats(uid, days)
    if avg[0] is None:
        bot.answer_callback_query(call.id, "Нет данных за этот период")
        return
    text = f"За {days} дней:\nНастроение: {avg[0]:.1f}/5\nУчеба: {avg[1]:.1f} ч/день\nСон: {avg[2]:.1f} ч/день"
    bot.send_message(uid, text)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data == "insights")  # ← вернул обработчик
def show_insights(call):
    uid = call.message.chat.id
    text = get_insights(uid)
    bot.send_message(uid, text)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("m_"))
def handle_mood(call):
    uid = call.message.chat.id
    user_states[uid]["temp"]["mood"] = int(call.data.split("_")[1])
    user_states[uid]["step"] = "work"
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("0.5 ч", callback_data="w_0.5"), types.InlineKeyboardButton("1 ч", callback_data="w_1"))
    kb.add(types.InlineKeyboardButton("2 ч", callback_data="w_2"), types.InlineKeyboardButton("4 ч", callback_data="w_4"), types.InlineKeyboardButton("Другое", callback_data="w_other"))
    bot.edit_message_text("Сколько часов учебы/работы?", uid, call.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith("w_"))
def handle_work(call):
    uid = call.message.chat.id
    if call.data == "w_other":
        user_states[uid]["step"] = "work_input"
        bot.edit_message_text("Напиши число часов (например, 3.5):", uid, call.message.message_id)
    else:
        user_states[uid]["temp"]["work"] = float(call.data.split("_")[1])
        user_states[uid]["step"] = "sleep"
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("6 ч", callback_data="s_6"), types.InlineKeyboardButton("7 ч", callback_data="s_7"), types.InlineKeyboardButton("8 ч", callback_data="s_8"))
        kb.add(types.InlineKeyboardButton("9 ч", callback_data="s_9"), types.InlineKeyboardButton("Другое", callback_data="s_other"))
        bot.edit_message_text("Сколько часов спал?", uid, call.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith("s_"))
def handle_sleep(call):
    uid = call.message.chat.id
    if call.data == "s_other":
        user_states[uid]["step"] = "sleep_input"
        bot.edit_message_text("Напиши число часов сна:", uid, call.message.message_id)
    else:
        user_states[uid]["temp"]["sleep"] = float(call.data.split("_")[1])
        user_states[uid]["step"] = "comment"
        skip_kb = types.InlineKeyboardMarkup()
        skip_kb.add(types.InlineKeyboardButton("Пропустить", callback_data="skip_comment"))
        bot.edit_message_text("Хочешь добавить комментарий? (Напиши текст или нажми Пропустить)", uid, call.message.message_id, reply_markup=skip_kb)

@bot.callback_query_handler(func=lambda call: call.data == "skip_comment")
def skip_comment(call):
    uid = call.message.chat.id
    save_record(uid, "Без комментария")

@bot.message_handler(func=lambda m: m.chat.id in user_states)
def handle_state_input(message):
    uid = message.chat.id
    step = user_states[uid].get("step")
    if step == "settings_reminder":
        try:
            hour = int(message.text)
            if 0 <= hour <= 23:
                conn = get_conn()
                conn.execute("INSERT OR REPLACE INTO settings (user_id, reminder_hour) VALUES (?, ?)", (uid, hour))
                conn.commit()
                conn.close()
                bot.send_message(uid, f"Напоминание установлено на {hour}:00", reply_markup=main_menu)
            else:
                bot.send_message(uid, "Введи число от 0 до 23")
        except:
            bot.send_message(uid, "Напиши число (час)")
        del user_states[uid]
        return

    try:
        if step == "work_input":
            user_states[uid]["temp"]["work"] = float(message.text.replace(",", "."))
            user_states[uid]["step"] = "sleep"
            kb = types.InlineKeyboardMarkup()
            kb.add(types.InlineKeyboardButton("6 ч", callback_data="s_6"), types.InlineKeyboardButton("7 ч", callback_data="s_7"), types.InlineKeyboardButton("8 ч", callback_data="s_8"))
            kb.add(types.InlineKeyboardButton("9 ч", callback_data="s_9"), types.InlineKeyboardButton("Другое", callback_data="s_other"))
            bot.send_message(uid, "Сколько часов спал?", reply_markup=kb)
        elif step == "sleep_input":
            user_states[uid]["temp"]["sleep"] = float(message.text.replace(",", "."))
            user_states[uid]["step"] = "comment"
            skip_kb = types.InlineKeyboardMarkup()
            skip_kb.add(types.InlineKeyboardButton("Пропустить", callback_data="skip_comment"))
            bot.send_message(uid, "Хочешь добавить комментарий? (Напиши текст или нажми Пропустить)", reply_markup=skip_kb)
        elif step == "comment":
            user_states[uid]["temp"]["comment"] = message.text
            save_record(uid, message.text)
    except ValueError:
        bot.send_message(uid, "Ошибка: введи число через точку (например, 3.5)")

def save_record(uid, comment):
    t = user_states[uid]["temp"]
    add_record(uid, t["mood"], t["work"], t["sleep"], t["comment"] if comment == "Без комментария" else comment)
    bot.send_message(uid, "Записано! Что дальше?", reply_markup=main_menu)
    del user_states[uid]

if __name__ == "__main__":
    print(" Бот запущен...")
    bot.polling(none_stop=True)