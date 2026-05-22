from db_handler import get_conn

def get_period_stats(user_id, days=7):
    from datetime import datetime, timedelta
    conn = get_conn()
    start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    cur = conn.execute(
        "SELECT AVG(mood), AVG(work_hours), AVG(sleep_hours) FROM records WHERE user_id=? AND date>=?",
        (user_id, start_date)
    )
    avg = cur.fetchone()
    conn.close()
    return avg

def get_insights(user_id):
    conn = get_conn()
    #  последнюю запись пользователя
    cur = conn.execute("SELECT mood, sleep_hours, work_hours FROM records WHERE user_id=? ORDER BY date DESC LIMIT 1", (user_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return "📉 Запиши хотя бы один день, чтобы я мог дать совет."

    mood, sleep, work = row['mood'], row['sleep_hours'], row['work_hours']
    tips = []

    #  Плохое настроение + мало сна
    if mood <= 2 and sleep < 6:
        tips.append(" Вижу, что ты мало спал и настроение не очень. Вот слова, которые помогут успокоиться и быстрее уснуть:")
        tips.append("• «Бисмика Аллахумма амуту ва ахья» (Во имя Твое, о Аллах, я засыпаю и просыпаюсь)")
        tips.append("• «Аллахумма инни а'удзу бика миналь-хамми валь-хазн» (О Аллах, я прибегаю к Тебе от тревоги и печали)")
        tips.append("• 33 раза: «СубханаЛлах, аль-хамду лиЛлах, Аллаху Акбар»")

    #  Только плохое настроение
    elif mood <= 2:
        tips.append(" Настроение сегодня низкое. Попробуй:")
        tips.append("• «Аллахумма инни ас'алюкаль-худа, ват-тукъа, валь-'афафа, валь-гъина»")
        tips.append("• Вспомни, что Аллах с теми, кто терпит. Сделай дуа и попроси облегчения.")

    #  Только мало сна
    elif sleep < 6:
        tips.append(" Ты мало спал. Для крепкого и спокойного сна полезно:")
        tips.append("• Прочитать Аят аль-Курси и последние суры Корана")
        tips.append("• Сделать омовение перед сном")
        tips.append("• «Бисмика Аллахумма амуту ва ахья»")

    #  Всё в норме
    else:
        tips.append(" Сегодня всё спокойно. Не забывай поминать Аллаха в течение дня — это успокаивает сердце и даёт баракат в учёбе.")

    return "\n".join(tips)