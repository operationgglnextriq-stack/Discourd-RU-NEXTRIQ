"""
NEXTRIQ Franchise Discord — Борис Карамышев (Украина)
=====================================================
Точная копия структуры NEXTRIQ Discord на русском языке.
Саиф (Nextriq) = Франчайзер (высший уровень)
Борис = Владелец (Owner) украинской франшизы

Запуск через GitHub Actions с BOT_TOKEN и SERVER_ID как secrets.
"""

import requests
import os
import time
import sys

BOT_TOKEN = os.environ.get("BOT_TOKEN")
SERVER_ID  = os.environ.get("SERVER_ID")

BASE    = "https://discord.com/api/v10"
HEADERS = {
    "Authorization": f"Bot {BOT_TOKEN}",
    "Content-Type":  "application/json"
}

# ─── API HELPER ───────────────────────────────────────────────────────

def api(method, endpoint, payload=None, retries=5):
    url = f"{BASE}{endpoint}"
    for attempt in range(retries):
        r = getattr(requests, method)(url, headers=HEADERS, json=payload)
        if r.status_code == 429:
            wait = r.json().get("retry_after", 2)
            print(f"  ⏳ Rate limit — ожидание {wait}с...")
            time.sleep(float(wait) + 0.5)
            continue
        if r.status_code in (200, 201):
            return r.json()
        print(f"  ⚠️  {method.upper()} {endpoint} → {r.status_code}: {r.text[:200]}")
        return None
    return None

# ─── ПРАВА ────────────────────────────────────────────────────────────

PERM_VIEW       = 1024
PERM_SEND       = 2048
PERM_READ_HIST  = 65536
PERM_REACT      = 64
PERM_ATTACH     = 32768
PERM_EMBED      = 16384
PERM_CONNECT    = 1048576
PERM_SPEAK      = 2097152
PERM_MANAGE_MSG = 8192
PERM_ALL_TEXT   = PERM_VIEW | PERM_SEND | PERM_READ_HIST | PERM_REACT | PERM_ATTACH | PERM_EMBED
PERM_READ_ONLY  = PERM_VIEW | PERM_READ_HIST | PERM_REACT

def allow(role_id, perms):
    return {"id": role_id, "type": 0, "allow": str(perms), "deny": "0"}

def deny(role_id, perms=PERM_VIEW):
    return {"id": role_id, "type": 0, "allow": "0", "deny": str(perms)}

def allow_everyone(ev):
    return {"id": ev, "type": 0, "allow": str(PERM_ALL_TEXT), "deny": "0"}

def deny_everyone(ev):
    return {"id": ev, "type": 0, "allow": "0", "deny": str(PERM_VIEW)}

# ─── СОЗДАНИЕ РОЛЕЙ И КАНАЛОВ ─────────────────────────────────────────

def create_role(name, color_hex, hoist=True, mentionable=True):
    res = api("post", f"/guilds/{SERVER_ID}/roles", {
        "name": name,
        "color": int(color_hex, 16),
        "hoist": hoist,
        "mentionable": mentionable
    })
    time.sleep(0.5)
    if res:
        print(f"  ✅ Роль: {name}")
        return res["id"]
    return None

def create_category(name, position, overwrites):
    res = api("post", f"/guilds/{SERVER_ID}/channels", {
        "name": name, "type": 4, "position": position,
        "permission_overwrites": overwrites
    })
    time.sleep(0.5)
    if res:
        print(f"\n📁 {name}")
        return res["id"]
    return None

def create_channel(name, cat_id, topic, overwrites, readonly=False):
    res = api("post", f"/guilds/{SERVER_ID}/channels", {
        "name": name, "type": 0, "parent_id": cat_id,
        "topic": topic, "permission_overwrites": overwrites
    })
    time.sleep(0.5)
    if res:
        lock = "🔒" if readonly else "  "
        print(f"  {lock} #{name}")
        return res["id"]
    return None

def create_voice(name, cat_id, overwrites):
    res = api("post", f"/guilds/{SERVER_ID}/channels", {
        "name": name, "type": 2, "parent_id": cat_id,
        "permission_overwrites": overwrites
    })
    time.sleep(0.5)
    if res:
        print(f"    🔊 {name}")

def delete_default():
    channels = api("get", f"/guilds/{SERVER_ID}/channels")
    if channels:
        for ch in channels:
            api("delete", f"/channels/{ch['id']}")
            time.sleep(0.3)

def pin_message(channel_id, content):
    msg = api("post", f"/channels/{channel_id}/messages", {"content": content})
    if msg:
        time.sleep(0.3)
        api("put", f"/channels/{channel_id}/pins/{msg['id']}")
        time.sleep(0.3)

# ═══════════════════════════════════════════════════════════════════
# ГЛАВНАЯ ФУНКЦИЯ
# ═══════════════════════════════════════════════════════════════════

def main():
    if not BOT_TOKEN or not SERVER_ID:
        print("❌ BOT_TOKEN или SERVER_ID не найдены")
        sys.exit(1)

    print("\n🚀 NEXTRIQ Franchise Discord (Украина) — настройка...\n")

    guild = api("get", f"/guilds/{SERVER_ID}")
    if not guild:
        print("❌ Не удалось подключиться к серверу")
        sys.exit(1)

    everyone_id = SERVER_ID
    print(f"✅ Сервер найден: {guild['name']}")

    print("\n🧹 Удаление стандартных каналов...")
    delete_default()

    # ══════════════════════════════════════════════════
    # РОЛИ
    # ══════════════════════════════════════════════════
    print("\n🎭 СОЗДАНИЕ РОЛЕЙ...")

    r = {}
    # Саиф — Франчайзер (высший уровень, невидимый управляющий)
    r["franchisor"]    = create_role("👑 Franchisor | Nextriq",  "FF6B00")  # Saif
    # Борис — Владелец украинской франшизы
    r["owner"]         = create_role("🚀 Владелец",              "E67E22")  # Boris
    # Менеджер по продажам
    r["manager"]       = create_role("🛡️ Менеджер продаж",      "8E44AD")
    # Технический со-основатель / Head of Tech
    r["tech"]          = create_role("⚡ Технический директор",  "27AE60")
    # Топ-сеттер (автоматически через Zapier)
    r["top_setter"]    = create_role("🏆 Топ-сеттер",            "F1C40F")
    # Сеттеры (appointment setters)
    r["setter"]        = create_role("📞 Сеттер",                "2980B9")
    # Новый сеттер (первые 2 недели)
    r["new_setter"]    = create_role("🆕 Новый сеттер",          "95A5A6")
    # Cold outreachers (холодные звонки/письма)
    r["outreacher"]    = create_role("📧 Аутричер",              "E74C3C")
    # Клоузеры
    r["closer"]        = create_role("🎯 Клоузер",               "C0392B")
    # Контент-криейтор
    r["creator"]       = create_role("🎬 Криейтор",              "E91E8C")
    # Амбассадоры
    r["ambassador"]    = create_role("🌟 Амбассадор",            "52BE80")
    # NEXTRIQ Bot
    r["bot"]           = create_role("🤖 NEXTRIQ Bot",           "5865F2", hoist=False)

    ev = everyone_id

    # Сокращения для удобства
    fr  = r["franchisor"]   # Saif
    ow  = r["owner"]        # Boris
    mgr = r["manager"]
    tech= r["tech"]
    ts  = r["top_setter"]
    s   = r["setter"]
    ns  = r["new_setter"]
    out = r["outreacher"]
    cl  = r["closer"]
    cr  = r["creator"]
    amb = r["ambassador"]

    # Группы по доступу
    management   = [fr, ow, mgr]
    leaders      = [fr, ow, mgr, tech]
    sales_team   = [fr, ow, mgr, ts, s, cl, out]
    intern_all   = [fr, ow, mgr, tech, ts, s, ns, out, cl, cr]
    content_team = [fr, ow, mgr, cr]
    amb_team     = [fr, ow, mgr, amb]
    closer_team  = [fr, ow, mgr, cl]
    setter_team  = [fr, ow, mgr, ts, s, out]

    print("\n📋 СОЗДАНИЕ КАНАЛОВ...")

    # ══════════════════════════════════════════════════
    # 1. ИНФОРМАЦИЯ
    # ══════════════════════════════════════════════════
    cat = create_category("📌 ИНФОРМАЦИЯ", 0, [allow_everyone(ev)])

    welkom_id = create_channel("добро-пожаловать-и-правила", cat,
        "Добро пожаловать в NEXTRIQ Украина! Правила сервера, объяснение ролей и структура команды.",
        [allow_everyone(ev), deny(ev, PERM_SEND)], readonly=True)

    create_channel("объявления", cat,
        "Официальные объявления от Владельца и Менеджера. Только они могут здесь публиковать.",
        [allow_everyone(ev), deny(ev, PERM_SEND),
         allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT)], readonly=True)

    create_channel("обновления-продуктов", cat,
        "Новые продукты, изменения цен, запуск кампаний. Проверяй перед каждым звонком клиенту.",
        [allow_everyone(ev), deny(ev, PERM_SEND),
         allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT)], readonly=True)

    # Специальный канал для связи Саиф ↔ Борис (виден всем, но постят только они)
    create_channel("franchisor-nextriq", cat,
        "📣 Официальные сообщения от NEXTRIQ (Саиф) — франчайзер. Обновления системы, новые продукты, изменения стандартов.",
        [allow_everyone(ev), deny(ev, PERM_SEND),
         allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT)], readonly=True)

    # ══════════════════════════════════════════════════
    # 2. КОМАНДА
    # ══════════════════════════════════════════════════
    cat = create_category("💬 КОМАНДА", 1,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in intern_all])

    create_channel("общий-чат", cat,
        "Общий чат для всей внутренней команды. Вопросы, обновления, всё что угодно — сюда.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in intern_all])

    create_channel("доступность", cat,
        "Каждый день указывай свою доступность. Формат: ✅ Имя — ДОСТУПЕН | часы | Фокус сегодня | или ❌ Имя — НЕДОСТУПЕН | причина",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in intern_all])

    create_channel("вопросы-менеджеру", cat,
        "Вопросы к менеджеру — только сюда, не в личку. Менеджер отвечает в течение 4 часов в рабочие дни.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in intern_all])

    # ══════════════════════════════════════════════════
    # 3. ЗНАНИЯ И СКРИПТЫ
    # ══════════════════════════════════════════════════
    cat = create_category("🧠 ЗНАНИЯ И СКРИПТЫ", 2,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in intern_all])

    create_channel("скрипты-продаж", cat,
        "Все скрипты продаж, информация о продуктах, FAQ. Читай ПЕРЕД каждым звонком. Обновляет менеджер.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in intern_all] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("обработка-возражений", cat,
        "Техники работы с возражениями по каждому типу продукта. Слишком дорого? Нет времени? Здесь найдёшь ответ.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in intern_all] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("одобренные-ссылки", cat,
        "Одобренные ссылки Instagram/TikTok для отправки потенциальным клиентам. Используй только их.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in intern_all] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("маркетинговые-материалы", cat,
        "Canva-ссылки, шаблоны, одобренные CTA и тексты для Stories. Только одобренные материалы для клиентов.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in intern_all] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("руководства", cat,
        "Ссылки на все руководства NEXTRIQ: Сеттер, Клоузер, Криейтор, Амбассадор, Менеджер.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in intern_all] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    # ══════════════════════════════════════════════════
    # 4. ПРОДАЖИ И РЕЗУЛЬТАТЫ
    # ══════════════════════════════════════════════════
    cat = create_category("📊 ПРОДАЖИ И РЕЗУЛЬТАТЫ", 3,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in sales_team])

    create_channel("обновления-crm", cat,
        "⚡ ZAPIER — Автоматически: новый лид добавлен в CRM → уведомление здесь. Не постить вручную.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in sales_team])

    dagrapport_id = create_channel("дейли-репорт", cat,
        "Каждый сеттер и аутричер публикует ежедневный отчёт ДО 18:00. Формат закреплён. Нет отчёта = не засчитывается.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in sales_team])

    create_channel("лидерборд", cat,
        "⚡ ZAPIER — Автоматически каждую пятницу в 16:00: топ-3 сеттеров и аутричеров недели.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in sales_team] +
        [allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("запланированные-звонки", cat,
        "⚡ ZAPIER — Автоматически: новая запись через Calendly → уведомление здесь. Клоузеры: проверяй каждый час.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in sales_team])

    create_channel("сделки-закрыты", cat,
        "🔥 ⚡ ZAPIER — Автоматически: сделка отмечена в CRM → уведомление + расчёт комиссии. Формат закреплён.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in sales_team])

    create_channel("платежи-получены", cat,
        "💰 ⚡ ZAPIER — Автоматически: оплата подтверждена → счётчик комиссии запущен. Только Владелец постит вручную.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in sales_team] +
        [allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("ноушоу", cat,
        "Клоузер сообщает о no-show сразу после пропущенного звонка. Формат: Клоузер | Клиент | Время | Причина | Действие.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in sales_team])

    # ══════════════════════════════════════════════════
    # 5. АУТРИЧ (отдельный отдел)
    # ══════════════════════════════════════════════════
    cat = create_category("📧 АУТРИЧ", 4,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, out, ts]])

    create_channel("мои-контакты", cat,
        "Аутричер вносит сюда каждый новый контакт. Формат: Компания | Контакт | Метод | Статус | Следующее действие.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, out, ts]])

    create_channel("скрипты-холодного-аутрича", cat,
        "Скрипты холодных звонков, email-шаблоны, LinkedIn-сообщения. Только одобренные скрипты использовать.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in [fr, ow, mgr, out]] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("лиды-переданы", cat,
        "Аутричер сообщает когда контакт переведён в лид для сеттера. Формат: Компания | Контакт | Почему передаётся.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, out, s, ts]])

    create_channel("результаты-аутрича", cat,
        "⚡ ZAPIER — Еженедельный автоматический обзор: количество контактов, конверсия в лиды, топ аутричер.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in [fr, ow, mgr, out]] +
        [allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    # ══════════════════════════════════════════════════
    # 6. ВЕБ-РАЗРАБОТКА И СДАЧА
    # ══════════════════════════════════════════════════
    cat = create_category("⚡ ВЕБ-РАЗРАБОТКА И СДАЧА", 5,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech, cl]])

    create_channel("запросы-демо", cat,
        "⚡ ZAPIER — Автоматически: запрос демо сайта через форму. Технический директор принимает в течение 24 часов.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech, cl]])

    create_channel("онбординг-клиента", cat,
        "После закрытия сделки: клоузер передаёт полную информацию о клиенте разработчику. Формат: Клиент | Пакет | Бриф | Дедлайн.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech, cl]])

    create_channel("активные-проекты", cat,
        "Обзор всех активных веб-проектов. Технический директор еженедельно обновляет статус.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech, cl]])

    create_channel("сдача-проектов", cat,
        "⚡ ZAPIER — Автоматически: проект завершён → уведомление. После сдачи: апсейл на хостинг $15/мес.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech, cl]])

    # ══════════════════════════════════════════════════
    # 7. AI И АВТОМАТИЗАЦИЯ
    # ══════════════════════════════════════════════════
    cat = create_category("🤖 AI И АВТОМАТИЗАЦИЯ", 6,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech]])

    create_channel("технические-вопросы", cat,
        "Технические вопросы для технического директора. Всегда здесь — не в личку. Ответ в течение 1 рабочего дня.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech]])

    create_channel("демо-примеры", cat,
        "Одобренные AI-демо и примеры проектов для показа клиентам. Только одобренные примеры.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in [fr, ow, mgr, tech]] +
        [allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(tech, PERM_ALL_TEXT)])

    create_channel("ai-агенты", cat,
        "Обновления по активным AI-агентам в разработке. Статусы, версии, изменения.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech]])

    create_channel("автоматизации", cat,
        "Документация всех активных Zapier/Make автоматизаций. Каждая автоматизация: название | триггер | действие | статус.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech]])

    create_channel("запросы-ai-демо", cat,
        "⚡ ZAPIER — Автоматически: запрос AI Intelligence Scan → уведомление. Технический директор и Владелец обрабатывают.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in [fr, ow, mgr, tech]])

    create_channel("запросы-программ", cat,
        "Маркетинговые данные: повторяющиеся проблемы с ПО — потенциальные новые продукты. 3+ одинаковые проблемы = оценка продукта.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in intern_all])

    # ══════════════════════════════════════════════════
    # 8. КОНТЕНТ И КРИЕЙТОРЫ
    # ══════════════════════════════════════════════════
    cat = create_category("🎨 КОНТЕНТ И КРИЕЙТОРЫ", 7,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in content_team + [mgr]])

    create_channel("контент-брифинги", cat,
        "Еженедельные брифинги от Владельца. Каждый понедельник. Только Владелец публикует. Это твоё задание на неделю.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in content_team + [mgr]] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("контент-планирование", cat,
        "Недельный план по каждому криейтору. Что делаешь, когда выходит в эфир, какой продукт продвигаешь?",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in content_team + [mgr]])

    create_channel("контент-опубликован", cat,
        "Публикуй ссылку + скриншот как только контент выходит. Формат: Платформа | Тип | CTA | Ссылка | Криейтор.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in content_team + [mgr]])

    create_channel("отслеживание-дм", cat,
        "Криейтор сообщает о входящих DM чтобы сеттер мог их перехватить. Формат: Платформа | От кого | Содержание | Срочность.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in content_team + [mgr, s, ts]])

    create_channel("обновления-кампаний", cat,
        "Активные кампании и еженедельные CTA-инструкции. Какой продукт в центре внимания? Какой CTA? Всегда проверяй перед публикацией.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in content_team + [mgr]])

    create_channel("библиотека-cta", cat,
        "Все одобренные призывы к действию по каждому продукту. Используй ТОЛЬКО из этого списка. Свои сначала согласуй.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in content_team + [mgr]] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    # ══════════════════════════════════════════════════
    # 9. АМБАССАДОРЫ
    # ══════════════════════════════════════════════════
    cat = create_category("🌟 АМБАССАДОРЫ", 8,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in amb_team])

    create_channel("добро-пожаловать-амбассадоры", cat,
        "Добро пожаловать в программу амбассадоров NEXTRIQ! Сначала читай руководство и выполни чек-лист онбординга.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in amb_team] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("руководство-и-правила", cat,
        "Ссылка на Руководство амбассадора и правила сервера. Обязательно к прочтению перед первой публикацией.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in amb_team] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("обновления-продуктов-амб", cat,
        "Обновления продуктов специально для амбассадоров. Новые цены, новые продукты. Всегда проверяй перед продвижением.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in amb_team] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(mgr, PERM_ALL_TEXT)])

    create_channel("брифинги-кампаний-амб", cat,
        "Еженедельные инструкции по контенту: тема, продукт, CTA, хэштеги. Каждый понедельник от Владельца.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in amb_team] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("шаблоны", cat,
        "Новые Canva-шаблоны и брендированные материалы. Не меняй идентичность бренда NEXTRIQ без разрешения.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in amb_team] +
        [allow(fr, PERM_ALL_TEXT | PERM_MANAGE_MSG),
         allow(ow, PERM_ALL_TEXT | PERM_MANAGE_MSG)])

    create_channel("чат-амбассадоров", cat,
        "Свободное общение амбассадоров. Обмен идеями, вопросы, совместная работа. Владелец и менеджер читают.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in amb_team])

    create_channel("идеи-контента", cat,
        "Делись идеями контента для NEXTRIQ. Формат: Платформа | Идея | Аудитория | Ожидаемый охват.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in amb_team])

    create_channel("победы-и-результаты", cat,
        "Празднуй успехи как амбассадор! Лиды, вирусный контент, позитивные реакции аудитории.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in amb_team])

    create_channel("вопросы-по-комиссии", cat,
        "Вопросы о расчёте или выплате комиссии. Менеджер отвечает в течение 2 рабочих дней. Дедлайн счёта: 5-е число месяца.",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in amb_team])

    create_channel("лидерборд-амбассадоры", cat,
        "⚡ ZAPIER — Ежемесячный автоматический обзор топ-амбассадоров по выручке.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in amb_team] +
        [allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    # ══════════════════════════════════════════════════
    # 10. ЭСКАЛАЦИЯ
    # ══════════════════════════════════════════════════
    cat = create_category("🚨 ЭСКАЛАЦИЯ", 9,
        [deny_everyone(ev),
         allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("согласование-кастома", cat,
        "Запросы на нестандартные цены или изменение объёма. Клоузер подаёт запрос — Владелец одобряет/отклоняет. Никогда не давай скидку без одобрения здесь.",
        [deny_everyone(ev),
         allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT),
         allow(cl, PERM_ALL_TEXT)])

    create_channel("проблемы-с-оплатой", cat,
        "Проблемы с платежами, чарджбэки, неоплаченные счета. Конфиденциальный канал.",
        [deny_everyone(ev),
         allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("жалобы-и-конфликты", cat,
        "Жалобы клиентов или внутренние конфликты команды. Строго конфиденциально.",
        [deny_everyone(ev),
         allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("проблемы-сеттеров", cat,
        "Менеджер докладывает Владельцу о проблемах сеттеров. Ошибки CRM, нарушения, неэффективность. Конфиденциально.",
        [deny_everyone(ev),
         allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    # СПЕЦИАЛЬНЫЙ — прямая линия Саиф ↔ Борис
    create_channel("nextriq-boris-direct", cat,
        "🔐 Прямая линия Саиф (Nextriq Franchisor) ↔ Борис (Владелец). Стратегические вопросы, роялти, обновления системы. Только они двое.",
        [deny_everyone(ev),
         allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT)])

    # ══════════════════════════════════════════════════
    # 11. МОТИВАЦИЯ
    # ══════════════════════════════════════════════════
    cat = create_category("🏆 МОТИВАЦИЯ", 10,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in intern_all])

    create_channel("победы-дня", cat,
        "Празднуй каждую победу — большую или маленькую. Закрытая сделка, активация Ink Approved, позитивный отзыв. Минимум одна победа в день!",
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT) for x in intern_all])

    create_channel("дашборд-менеджера", cat,
        "Менеджер публикует еженедельный обзор команды каждую пятницу. Результаты, достижения, точки роста. Только менеджер и Владелец публикуют.",
        [deny_everyone(ev)] + [allow(x, PERM_READ_ONLY) for x in intern_all] +
        [allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    # ══════════════════════════════════════════════════
    # 12. УПРАВЛЕНИЕ
    # ══════════════════════════════════════════════════
    cat = create_category("🗂️ УПРАВЛЕНИЕ", 11,
        [deny_everyone(ev),
         allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("борис-менеджер", cat,
        "Прямая линия Борис ↔ Менеджер. Стратегические обновления, решения, конфиденциальные вопросы.",
        [deny_everyone(ev), allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("доступность-команды", cat,
        "Обзор расписания команды, отпуска и отсутствия. Менеджер ведёт этот канал для отчётности перед Владельцем.",
        [deny_everyone(ev), allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("обработка-комиссий", cat,
        "Ежемесячный обзор комиссий. До 5-го числа каждого месяца. Менеджер подаёт — Владелец проверяет и подтверждает выплату.",
        [deny_everyone(ev), allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT)])

    create_channel("анализ-рынка", cat,
        "Еженедельная сводка болей клиентов от сеттеров и аутричеров для роадмапа продуктов. Менеджер публикует каждую пятницу топ 3-5 проблем.",
        [deny_everyone(ev), allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT), allow(mgr, PERM_ALL_TEXT), allow(tech, PERM_ALL_TEXT)])

    # РОЯЛТИ канал (для отчётности перед Nextriq)
    create_channel("royalty-nextriq", cat,
        "📊 Ежемесячный отчёт о выручке для NEXTRIQ (Саиф). Борис отправляет до 5-го числа: общая выручка | 20% роялти | подтверждение оплаты.",
        [deny_everyone(ev), allow(fr, PERM_ALL_TEXT), allow(ow, PERM_ALL_TEXT)])

    # ══════════════════════════════════════════════════
    # 13. ГОЛОСОВЫЕ КАНАЛЫ
    # ══════════════════════════════════════════════════
    cat = create_category("🔊 ГОЛОСОВЫЕ КАНАЛЫ", 12,
        [deny_everyone(ev)] + [allow(x, PERM_ALL_TEXT | PERM_CONNECT | PERM_SPEAK) for x in intern_all])

    for vname, allowed in [
        ("🔊 Общий",                    intern_all),
        ("📅 Еженедельный митинг",       intern_all),
        ("🎯 Комната клоузеров",         [fr, ow, mgr, cl]),
        ("📞 Комната сеттеров",          [fr, ow, mgr, s, ts, ns]),
        ("📧 Комната аутричеров",        [fr, ow, mgr, out]),
        ("🎬 Комната криейторов",        [fr, ow, mgr, cr]),
        ("📍 1-на-1 с менеджером",       [fr, ow, mgr]),
        ("👑 Nextriq ↔ Борис",          [fr, ow]),
    ]:
        api("post", f"/guilds/{SERVER_ID}/channels", {
            "name": vname, "type": 2, "parent_id": cat,
            "permission_overwrites":
                [deny_everyone(ev)] + [allow(x, PERM_CONNECT | PERM_SPEAK | PERM_VIEW) for x in allowed]
        })
        time.sleep(0.5)
        print(f"    🔊 {vname}")

    # ══════════════════════════════════════════════════
    # ПРИВЕТСТВЕННОЕ СООБЩЕНИЕ
    # ══════════════════════════════════════════════════
    if welkom_id:
        print("\n📌 Закрепление приветственного сообщения...")
        welkom_tekst = """
# 🚀 Добро пожаловать в NEXTRIQ Украина!

**NEXTRIQ | Business Intelligence для украинского бизнеса**

---

## 🗺️ Структура сервера

**📌 ИНФОРМАЦИЯ** — Читают все, публикуют только Владелец/Менеджер
**💬 КОМАНДА** — Общий чат внутренней команды
**🧠 ЗНАНИЯ И СКРИПТЫ** — Скрипты, возражения, материалы (только чтение)
**📊 ПРОДАЖИ И РЕЗУЛЬТАТЫ** — Дейли-репорт, сделки, платежи, лидерборд
**📧 АУТРИЧ** — Отдел холодных звонков и писем
**⚡ ВЕБ-РАЗРАБОТКА** — Веб-проекты и сдача
**🤖 AI И АВТОМАТИЗАЦИЯ** — Технические вопросы, AI-агенты
**🎨 КОНТЕНТ** — Брифинги, планирование, CTA
**🌟 АМБАССАДОРЫ** — Отдельная секция для амбассадоров
**🚨 ЭСКАЛАЦИЯ** — Только Владелец, Франчайзер и Менеджер
**🏆 МОТИВАЦИЯ** — Победы и еженедельный обзор
**🗂️ УПРАВЛЕНИЕ** — Только Владелец и Менеджер
**🔊 ГОЛОСОВЫЕ** — Голосовые каналы

---

## 📋 Правила сервера

1. **Уважение** — Профессиональное общение со всеми
2. **CRM обязателен** — Каждый разговор фиксируется, включая отказы
3. **Дейли-репорт** — Каждый сеттер/аутричер до 18:00 каждый день
4. **Ответ на DM** — Входящие DM в течение 2 часов
5. **Без скидок** — Никогда без одобрения в #согласование-кастома
6. **AI Scan всегда первый** — Никогда не продавай AI Agency без AI Scan
7. **Правильный канал** — Пиши в нужном канале, не всё в общий чат
8. **Конфиденциальность** — Что на сервере — остаётся на сервере

---

## 🏷️ Роли

| Роль | Кто |
|------|-----|
| 👑 Franchisor Nextriq | Саиф (NEXTRIQ, Нидерланды) |
| 🚀 Владелец | Борис Карамышев |
| 🛡️ Менеджер продаж | Менеджер команды |
| ⚡ Технический директор | Тех. со-основатель |
| 🏆 Топ-сеттер | Лучший сеттер недели (авто) |
| 📞 Сеттер | Аппойнтмент-сеттеры |
| 🆕 Новый сеттер | Первые 2 недели |
| 📧 Аутричер | Холодный аутрич |
| 🎯 Клоузер | Клоузеры |
| 🎬 Криейтор | Контент-криейтор |
| 🌟 Амбассадор | Амбассадоры |

---

**Вопросы?** → #вопросы-менеджеру
**Проблемы?** → Прямо к Борису или Менеджеру

*NEXTRIQ Украина — Построено для масштаба. Управляется как команда.*
"""
        pin_message(welkom_id, welkom_tekst)
        print("  ✅ Приветственное сообщение закреплено!")

    # ══════════════════════════════════════════════════
    # ГОТОВО
    # ══════════════════════════════════════════════════
    print("\n" + "="*55)
    print("✅ NEXTRIQ Franchise Discord (Украина) готов!")
    print("="*55)
    print("""
Создано:
  ✅ 12 ролей с цветами и иерархией
  ✅ 13 категорий
  ✅ 55+ каналов с описаниями и правами
  ✅ Отдельный отдел аутрича
  ✅ Прямые каналы Саиф ↔ Борис
  ✅ Канал роялти для ежемесячных отчётов
  ✅ Приветственное сообщение закреплено

Следующие шаги:
  1. Дай себе роль 👑 Franchisor | Nextriq
  2. Дай Борису роль 🚀 Владелец
  3. Пригласи команду Бориса
  4. Подключи Zapier автоматизации
""")

if __name__ == "__main__":
    main()
