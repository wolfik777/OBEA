"""Команды пользователей"""
from datetime import datetime, timedelta
from database import Database
from utils.economy import format_money, calculate_daily_bonus, casino_win, duel_result
from utils.roles import get_role_name
import json


def cmd_help(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Показать список команд"""
    user_role = bot.get_user_role(user_id, chat_id)
    
    help_text = "📋 Доступные команды:\n\n"
    
    # Команды пользователей
    help_text += "👤 Команды пользователей:\n"
    help_text += "/help - список команд\n"
    help_text += "/info - официальные ресурсы проекта\n"
    help_text += "/правила - правила чата\n"
    help_text += "/правилабота - правила использования бота\n"
    help_text += "/infobot - официальные ресурсы бота\n"
    help_text += "/stats - информация о пользователе\n"
    help_text += "/getid - узнать оригинальный ID\n"
    help_text += "/q - выход из беседы\n"
    help_text += "/приз - ежедневный бонус\n"
    help_text += "/баланс - посмотреть баланс\n"
    help_text += "/дуэль [сумма] - создать дуэль\n"
    help_text += "/передать [ID] [сумма] - передать монеты\n"
    help_text += "/топ - топ богатых\n"
    help_text += "/положить [сумма] - положить в банк\n"
    help_text += "/снять [сумма] - снять с банка\n"
    help_text += "/благо [сумма] - благотворительность\n"
    help_text += "/топблаго - топ благотворителей\n"
    help_text += "/buyvip - купить VIP статус\n"
    help_text += "/казино [ставка] - игра в казино\n"
    help_text += "/promo [код] - активировать промо-код\n"
    help_text += "/promolist - список активированных промо\n\n"
    
    # Команды модераторов
    if bot.db.get_user_role(user_id, chat_id) in ['moderator', 'senior_moderator', 'admin', 'senior_admin', 'deputy_special_admin', 'special_admin', 'owner']:
        help_text += "👮 Команды модераторов:\n"
        help_text += "/setnick [ID] [ник] - установить ник\n"
        help_text += "/removenick [ID] - удалить ник\n"
        help_text += "/getnick [ID] - проверить ник\n"
        help_text += "/kick [ID] - исключить пользователя\n"
        help_text += "/warn [ID] [причина] - выдать варн\n"
        help_text += "/unwarn [ID] - снять варн\n"
        help_text += "/getwarn [ID] - информация о варнах\n"
        help_text += "/mute [ID] [время] - замутить\n"
        help_text += "/unmute [ID] - размутить\n"
        help_text += "/clear [количество] - очистить сообщения\n\n"
    
    # Команды старших модераторов
    if bot.db.get_user_role(user_id, chat_id) in ['senior_moderator', 'admin', 'senior_admin', 'deputy_special_admin', 'special_admin', 'owner']:
        help_text += "🛡 Команды старших модераторов:\n"
        help_text += "/ban [ID] [причина] - забанить\n"
        help_text += "/unban [ID] - разбанить\n"
        help_text += "/addmoder [ID] - выдать модератора\n"
        help_text += "/removerole [ID] [роль] - забрать роль\n\n"
    
    bot.send_message(chat_id, help_text)


def cmd_info(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Официальные ресурсы проекта"""
    chat = bot.db.get_chat(chat_id)
    info = chat.get('info', '') if chat else ''
    
    if info:
        bot.send_message(chat_id, f"📢 Официальные ресурсы проекта:\n\n{info}")
    else:
        bot.send_message(chat_id, "ℹ️ Информация о ресурсах проекта не установлена")


def cmd_rules(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Правила чата"""
    chat = bot.db.get_chat(chat_id)
    rules = chat.get('rules', '') if chat else ''
    
    if rules:
        bot.send_message(chat_id, f"📜 Правила чата:\n\n{rules}")
    else:
        bot.send_message(chat_id, "ℹ️ Правила чата не установлены")


def cmd_bot_rules(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Правила использования бота"""
    rules_text = """🤖 Правила использования бота:

1. Используйте команды корректно
2. Не спамьте командами
3. Уважайте других пользователей
4. Следуйте правилам чата"""
    
    bot.send_message(chat_id, rules_text)


def cmd_bot_info(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Официальные ресурсы бота"""
    info_text = """🤖 Официальные ресурсы бота:

📝 GitHub: [ссылка на репозиторий]
💬 Поддержка: [ссылка на чат]
📊 Статистика: [ссылка на статистику]"""
    
    bot.send_message(chat_id, info_text)


def cmd_stats(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Статистика пользователя"""
    target_id = int(args[0]) if args and args[0].isdigit() else user_id
    
    user = bot.db.get_user(target_id)
    if not user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    # Получить ник
    nickname = user.get('nickname', '')
    name_text = f"{nickname} " if nickname else ""
    
    # Проверка VIP
    vip_until = user.get('vip_until', 0)
    is_vip = vip_until and vip_until > datetime.now().timestamp()
    
    vip_text = ""
    if is_vip:
        days_left = int((vip_until - datetime.now().timestamp()) / 86400)
        hours_left = int(((vip_until - datetime.now().timestamp()) % 86400) / 3600)
        minutes_left = int(((vip_until - datetime.now().timestamp()) % 3600) / 60)
        vip_text = f"\n⏳ До окончания статуса: {days_left}д {hours_left}ч {minutes_left}м"
    
    # Лимит ежедневного бонуса
    last_daily = user.get('last_daily')
    daily_limit = 500000
    if last_daily:
        last_daily_dt = datetime.fromtimestamp(last_daily)
        if (datetime.now() - last_daily_dt).days < 1:
            daily_limit = 0
    
    stats = f"""💰 У пользователя {name_text}{format_money(user.get('balance', 0))}
🏛 Счет в банке: {format_money(user.get('bank_balance', 0))}
🏆 Дуэлей выиграно: {user.get('duels_won', 0)}
💔 Дуэлей проиграно: {user.get('duels_lost', 0)}
🎉 Всего выиграно: {format_money(user.get('total_won', 0))}
💰 Всего проиграно: {format_money(user.get('total_lost', 0))}
📤 Отправлено переводами: {format_money(user.get('sent_transfers', 0))}
📥 Получено переводами: {format_money(user.get('received_transfers', 0))}
⭐ Статус: {"VIP" if is_vip else "Обычный"}{vip_text}
🔄 Остаток лимита на сегодня: {format_money(daily_limit)} / {format_money(500000)}"""
    
    bot.send_message(chat_id, stats)


def cmd_getid(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Узнать оригинальный ID"""
    user = bot.db.get_user(user_id)
    original_id = user.get('original_id', user_id) if user else user_id
    
    bot.send_message(chat_id, f"🆔 Ваш оригинальный ID: {original_id}")


def cmd_leave(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выход из беседы"""
    try:
        bot.api.messages.removeChatUser(
            chat_id=chat_id,
            user_id=user_id
        )
    except Exception as e:
        bot.send_message(chat_id, "❌ Не удалось выйти из беседы")


def cmd_daily(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Ежедневный бонус"""
    user = bot.db.get_user(user_id)
    if not user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    last_daily = user.get('last_daily')
    now = datetime.now().timestamp()
    
    # Проверка на уже полученный бонус сегодня
    if last_daily:
        last_daily_dt = datetime.fromtimestamp(last_daily)
        if (datetime.now() - last_daily_dt).days < 1:
            bot.send_message(chat_id, "❌ Вы уже получили ежедневный бонус сегодня")
            return
    
    # Вычисление бонуса
    bonus_config = bot.config.get('daily_bonus', {'min': 1000, 'max': 10000})
    bonus = calculate_daily_bonus(bonus_config['min'], bonus_config['max'])
    
    # Обновление баланса
    bot.db.update_user_balance(user_id, bonus)
    
    # Обновление времени последнего бонуса
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET last_daily = ? WHERE user_id = ?", (now, user_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"🎉 Вы получили ежедневный бонус: {format_money(bonus)}")


def cmd_balance(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Посмотреть баланс"""
    user = bot.db.get_user(user_id)
    if not user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    balance = user.get('balance', 0)
    bank_balance = user.get('bank_balance', 0)
    
    bot.send_message(chat_id, f"💰 Ваш баланс: {format_money(balance)}\n🏛 В банке: {format_money(bank_balance)}")


def cmd_duel(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Создать дуэль"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /дуэль [сумма]")
        return
    
    try:
        bet = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверная сумма")
        return
    
    duel_config = bot.config.get('duel', {'min_bet': 100, 'max_bet': 1000000})
    if bet < duel_config['min_bet'] or bet > duel_config['max_bet']:
        bot.send_message(chat_id, f"❌ Сумма должна быть от {format_money(duel_config['min_bet'])} до {format_money(duel_config['max_bet'])}")
        return
    
    user = bot.db.get_user(user_id)
    if not user or user.get('balance', 0) < bet:
        bot.send_message(chat_id, "❌ Недостаточно средств")
        return
    
    # Создание дуэли
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO duels (chat_id, creator_id, bet, active)
        VALUES (?, ?, ?, 1)
    """, (chat_id, user_id, bet))
    duel_id = cursor.lastrowid
    
    # Списание средств
    bot.db.update_user_balance(user_id, -bet)
    conn.commit()
    conn.close()
    
    # Клавиатура для вступления в дуэль
    keyboard = {
        "inline": True,
        "buttons": [[
            {
                "action": {
                    "type": "text",
                    "label": "⚔️ Вступить в дуэль",
                    "payload": json.dumps({"duel_id": duel_id})
                },
                "color": "primary"
            }
        ]]
    }
    
    bot.send_message(chat_id, f"⚔️ Дуэль на {format_money(bet)} создана!\nНажми на кнопку чтобы вступить.", keyboard)


def cmd_transfer(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Передать монеты"""
    if len(args) < 2:
        bot.send_message(chat_id, "❌ Использование: /передать [ID] [сумма]")
        return
    
    try:
        target_id = int(args[0])
        amount = int(args[1])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверные параметры")
        return
    
    if amount <= 0:
        bot.send_message(chat_id, "❌ Сумма должна быть положительной")
        return
    
    user = bot.db.get_user(user_id)
    if not user or user.get('balance', 0) < amount:
        bot.send_message(chat_id, "❌ Недостаточно средств")
        return
    
    target_user = bot.db.get_user(target_id)
    if not target_user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    # Перевод
    bot.db.update_user_balance(user_id, -amount)
    bot.db.update_user_balance(target_id, amount)
    
    # Обновление статистики
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET sent_transfers = sent_transfers + ? WHERE user_id = ?", (amount, user_id))
    cursor.execute("UPDATE users SET received_transfers = received_transfers + ? WHERE user_id = ?", (amount, target_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Вы передали {format_money(amount)} пользователю [id{target_id}|пользователю]")


def cmd_top(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Топ богатых"""
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_id, balance, nickname 
        FROM users 
        ORDER BY balance DESC 
        LIMIT 10
    """)
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        bot.send_message(chat_id, "📊 Топ пуст")
        return
    
    top_text = "💰 Топ самых богатых пользователей:\n\n"
    for i, row in enumerate(rows, 1):
        nickname = row['nickname'] or f"Пользователь {row['user_id']}"
        top_text += f"{i}. {nickname} - {format_money(row['balance'])}\n"
    
    bot.send_message(chat_id, top_text)


def cmd_deposit(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Положить в банк"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /положить [сумма]")
        return
    
    try:
        amount = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверная сумма")
        return
    
    if amount <= 0:
        bot.send_message(chat_id, "❌ Сумма должна быть положительной")
        return
    
    user = bot.db.get_user(user_id)
    if not user or user.get('balance', 0) < amount:
        bot.send_message(chat_id, "❌ Недостаточно средств")
        return
    
    # Перевод в банк
    bot.db.update_user_balance(user_id, -amount)
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET bank_balance = bank_balance + ? WHERE user_id = ?", (amount, user_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Вы положили {format_money(amount)} в банк")


def cmd_withdraw(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Снять с банка"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /снять [сумма]")
        return
    
    try:
        amount = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверная сумма")
        return
    
    if amount <= 0:
        bot.send_message(chat_id, "❌ Сумма должна быть положительной")
        return
    
    user = bot.db.get_user(user_id)
    if not user or user.get('bank_balance', 0) < amount:
        bot.send_message(chat_id, "❌ Недостаточно средств в банке")
        return
    
    # Снятие с банка
    bot.db.update_user_balance(user_id, amount)
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET bank_balance = bank_balance - ? WHERE user_id = ?", (amount, user_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Вы сняли {format_money(amount)} с банка")


def cmd_charity(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Благотворительность"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /благо [сумма]")
        return
    
    try:
        amount = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверная сумма")
        return
    
    if amount <= 0:
        bot.send_message(chat_id, "❌ Сумма должна быть положительной")
        return
    
    user = bot.db.get_user(user_id)
    if not user or user.get('balance', 0) < amount:
        bot.send_message(chat_id, "❌ Недостаточно средств")
        return
    
    # Списание средств
    bot.db.update_user_balance(user_id, -amount)
    
    # Обновление статистики благотворительности
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET charity_sent = charity_sent + ? WHERE user_id = ?", (amount, user_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"❤️ Вы отправили {format_money(amount)} в благотворительность")


def cmd_top_charity(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Топ благотворителей"""
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_id, charity_sent, nickname 
        FROM users 
        WHERE charity_sent > 0
        ORDER BY charity_sent DESC 
        LIMIT 10
    """)
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        bot.send_message(chat_id, "📊 Топ пуст")
        return
    
    top_text = "❤️ Топ отправителей монет в благотворительность:\n\n"
    for i, row in enumerate(rows, 1):
        nickname = row['nickname'] or f"Пользователь {row['user_id']}"
        top_text += f"{i}. {nickname} - {format_money(row['charity_sent'])}\n"
    
    bot.send_message(chat_id, top_text)


def cmd_buy_vip(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Купить VIP статус"""
    vip_price = 100000
    vip_days = 30
    
    user = bot.db.get_user(user_id)
    if not user or user.get('balance', 0) < vip_price:
        bot.send_message(chat_id, f"❌ Недостаточно средств. Стоимость VIP: {format_money(vip_price)}")
        return
    
    # Покупка VIP
    bot.db.update_user_balance(user_id, -vip_price)
    
    vip_until = datetime.now().timestamp() + (vip_days * 86400)
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET vip_until = ? WHERE user_id = ?", (vip_until, user_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"⭐ Вы купили VIP статус на {vip_days} дней")


def cmd_promo(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Получить бонус (устаревшая команда)"""
    bot.send_message(chat_id, "ℹ️ Используйте /promo [код] для активации промо-кода")


def cmd_open_deposit(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Открыть депозит (только для VIP)"""
    user = bot.db.get_user(user_id)
    if not user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    vip_until = user.get('vip_until', 0)
    if not vip_until or vip_until <= datetime.now().timestamp():
        bot.send_message(chat_id, "❌ Эта функция доступна только для VIP пользователей")
        return
    
    if not args:
        bot.send_message(chat_id, "❌ Использование: /открытьдепозит [сумма] [дни]")
        return
    
    try:
        amount = int(args[0])
        days = int(args[1]) if len(args) > 1 else 30
    except ValueError:
        bot.send_message(chat_id, "❌ Неверные параметры")
        return
    
    if amount <= 0 or days <= 0:
        bot.send_message(chat_id, "❌ Параметры должны быть положительными")
        return
    
    if user.get('balance', 0) < amount:
        bot.send_message(chat_id, "❌ Недостаточно средств")
        return
    
    # Открытие депозита
    bot.db.update_user_balance(user_id, -amount)
    deposit_until = datetime.now().timestamp() + (days * 86400)
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users 
        SET deposit_balance = deposit_balance + ?, 
            deposit_until = ?
        WHERE user_id = ?
    """, (amount, deposit_until, user_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Депозит на {format_money(amount)} открыт на {days} дней")


def cmd_close_deposit(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Закрыть депозит"""
    user = bot.db.get_user(user_id)
    if not user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    deposit_balance = user.get('deposit_balance', 0)
    deposit_until = user.get('deposit_until', 0)
    
    if deposit_balance == 0:
        bot.send_message(chat_id, "❌ У вас нет активного депозита")
        return
    
    # Вычисление процентов
    if deposit_until > datetime.now().timestamp():
        days = int((deposit_until - datetime.now().timestamp()) / 86400)
    else:
        days = 0
    
    # Закрытие депозита
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET deposit_balance = 0, deposit_until = 0 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    
    bot.db.update_user_balance(user_id, deposit_balance)
    
    bot.send_message(chat_id, f"✅ Депозит закрыт. Возвращено: {format_money(deposit_balance)}")


def cmd_casino(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Игра в казино"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /казино [ставка]")
        return
    
    try:
        bet = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверная ставка")
        return
    
    if bet <= 0:
        bot.send_message(chat_id, "❌ Ставка должна быть положительной")
        return
    
    user = bot.db.get_user(user_id)
    if not user or user.get('balance', 0) < bet:
        bot.send_message(chat_id, "❌ Недостаточно средств")
        return
    
    # Игра
    won, win_amount = casino_win(bet)
    
    if won:
        bot.db.update_user_balance(user_id, win_amount - bet)
        conn = bot.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET total_won = total_won + ? WHERE user_id = ?", (win_amount - bet, user_id))
        conn.commit()
        conn.close()
        bot.send_message(chat_id, f"🎉 Вы выиграли! Ваш выигрыш: {format_money(win_amount - bet)}")
    else:
        bot.db.update_user_balance(user_id, -bet)
        conn = bot.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET total_lost = total_lost + ? WHERE user_id = ?", (bet, user_id))
        conn.commit()
        conn.close()
        bot.send_message(chat_id, f"💔 Вы проиграли {format_money(bet)}")


def cmd_activate_promo(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Активировать промо-код"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /promo [код]")
        return
    
    promo_code = args[0].upper()
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    
    # Проверка промо-кода
    cursor.execute("SELECT * FROM promo_codes WHERE code = ?", (promo_code,))
    promo = cursor.fetchone()
    
    if not promo:
        conn.close()
        bot.send_message(chat_id, "❌ Промо-код не найден")
        return
    
    # Проверка использования
    cursor.execute("""
        SELECT COUNT(*) as count 
        FROM promo_activations 
        WHERE user_id = ? AND promo_code = ?
    """, (user_id, promo_code))
    activation_count = cursor.fetchone()['count']
    
    if activation_count > 0:
        conn.close()
        bot.send_message(chat_id, "❌ Вы уже активировали этот промо-код")
        return
    
    # Проверка лимита использований
    if promo['uses_left'] <= 0:
        conn.close()
        bot.send_message(chat_id, "❌ Промо-код исчерпан")
        return
    
    # Активация
    reward = promo['reward']
    bot.db.update_user_balance(user_id, reward)
    
    cursor.execute("""
        UPDATE promo_codes 
        SET uses_left = uses_left - 1 
        WHERE code = ?
    """, (promo_code,))
    
    cursor.execute("""
        INSERT INTO promo_activations (user_id, promo_code)
        VALUES (?, ?)
    """, (user_id, promo_code))
    
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Промо-код активирован! Вы получили {format_money(reward)}")


def cmd_promo_list(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Список активированных промо-кодов"""
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT promo_code, activated_at 
        FROM promo_activations 
        WHERE user_id = ?
        ORDER BY activated_at DESC
        LIMIT 20
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        bot.send_message(chat_id, "📋 Вы не активировали ни одного промо-кода")
        return
    
    promo_text = "📋 Ваши активированные промо-коды:\n\n"
    for row in rows:
        promo_text += f"• {row['promo_code']}\n"
    
    bot.send_message(chat_id, promo_text)

