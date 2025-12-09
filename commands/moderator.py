"""Команды модераторов"""
from datetime import datetime, timedelta
from database import Database
from utils.roles import has_permission, get_role_name


def cmd_setnick(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Установить ник пользователю"""
    if len(args) < 2:
        bot.send_message(chat_id, "❌ Использование: /setnick [ID] [ник]")
        return
    
    try:
        target_id = int(args[0])
        nickname = ' '.join(args[1:])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET nickname = ? WHERE user_id = ?", (nickname, target_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Ник пользователя [id{target_id}|пользователя] установлен: {nickname}")


def cmd_removenick(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Удалить ник пользователя"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /removenick [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET nickname = NULL WHERE user_id = ?", (target_id,))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Ник пользователя [id{target_id}|пользователя] удален")


def cmd_getnick(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Проверить ник пользователя"""
    target_id = int(args[0]) if args and args[0].isdigit() else user_id
    
    user = bot.db.get_user(target_id)
    if not user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    nickname = user.get('nickname')
    if nickname:
        bot.send_message(chat_id, f"📝 Ник пользователя [id{target_id}|пользователя]: {nickname}")
    else:
        bot.send_message(chat_id, f"ℹ️ У пользователя [id{target_id}|пользователя] нет ника")


def cmd_kick(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Исключить пользователя"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /kick [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    # Проверка прав
    target_role = bot.get_user_role(target_id, chat_id)
    user_role = bot.get_user_role(user_id, chat_id)
    
    if has_permission(target_role, user_role):
        bot.send_message(chat_id, "❌ Нельзя исключить пользователя с равными или большими правами")
        return
    
    try:
        bot.api.messages.removeChatUser(
            chat_id=chat_id,
            user_id=target_id
        )
        bot.send_message(chat_id, f"✅ Пользователь [id{target_id}|пользователь] исключен из беседы")
    except Exception as e:
        bot.send_message(chat_id, "❌ Не удалось исключить пользователя")


def cmd_warn(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать предупреждение"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /warn [ID] [причина]")
        return
    
    try:
        target_id = int(args[0])
        reason = ' '.join(args[1:]) if len(args) > 1 else 'Не указана'
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    # Проверка прав
    target_role = bot.get_user_role(target_id, chat_id)
    user_role = bot.get_user_role(user_id, chat_id)
    
    if has_permission(target_role, user_role):
        bot.send_message(chat_id, "❌ Нельзя выдать варн пользователю с равными или большими правами")
        return
    
    # Добавление варна
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO warns (user_id, chat_id, moderator_id, reason, active)
        VALUES (?, ?, ?, ?, 1)
    """, (target_id, chat_id, user_id, reason))
    
    cursor.execute("UPDATE users SET warns = warns + 1 WHERE user_id = ?", (target_id,))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"⚠️ Пользователю [id{target_id}|пользователю] выдано предупреждение\nПричина: {reason}")


def cmd_unwarn(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Снять предупреждение"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /unwarn [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE warns 
        SET active = 0 
        WHERE user_id = ? AND chat_id = ? AND active = 1
        LIMIT 1
    """, (target_id, chat_id))
    
    if cursor.rowcount > 0:
        cursor.execute("UPDATE users SET warns = warns - 1 WHERE user_id = ? AND warns > 0", (target_id,))
        conn.commit()
        conn.close()
        bot.send_message(chat_id, f"✅ Предупреждение снято с пользователя [id{target_id}|пользователя]")
    else:
        conn.close()
        bot.send_message(chat_id, "❌ У пользователя нет активных предупреждений")


def cmd_getwarn(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Информация о предупреждениях"""
    target_id = int(args[0]) if args and args[0].isdigit() else user_id
    
    user = bot.db.get_user(target_id)
    if not user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) as count 
        FROM warns 
        WHERE user_id = ? AND chat_id = ? AND active = 1
    """, (target_id, chat_id))
    active_warns = cursor.fetchone()['count']
    
    cursor.execute("""
        SELECT reason, created_at, moderator_id
        FROM warns 
        WHERE user_id = ? AND chat_id = ? AND active = 1
        ORDER BY created_at DESC
    """, (target_id, chat_id))
    warns_list = cursor.fetchall()
    conn.close()
    
    warn_text = f"⚠️ Активные предупреждения: {active_warns}\n\n"
    if warns_list:
        for warn in warns_list:
            warn_text += f"• {warn['reason']}\n"
    else:
        warn_text += "Нет активных предупреждений"
    
    bot.send_message(chat_id, warn_text)


def cmd_mute(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Замутить пользователя"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /mute [ID] [время в минутах]")
        return
    
    try:
        target_id = int(args[0])
        minutes = int(args[1]) if len(args) > 1 else 60
    except ValueError:
        bot.send_message(chat_id, "❌ Неверные параметры")
        return
    
    # Проверка прав
    target_role = bot.get_user_role(target_id, chat_id)
    user_role = bot.get_user_role(user_id, chat_id)
    
    if has_permission(target_role, user_role):
        bot.send_message(chat_id, "❌ Нельзя замутить пользователя с равными или большими правами")
        return
    
    mute_until = datetime.now().timestamp() + (minutes * 60)
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET mute_until = ? WHERE user_id = ?", (mute_until, target_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"🔇 Пользователь [id{target_id}|пользователь] замучен на {minutes} минут")


def cmd_unmute(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Размутить пользователя"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /unmute [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET mute_until = 0 WHERE user_id = ?", (target_id,))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"🔊 Пользователь [id{target_id}|пользователь] размучен")


def cmd_clear(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Очистить сообщения"""
    count = int(args[0]) if args and args[0].isdigit() else 10
    
    if count > 100:
        count = 100
    
    bot.send_message(chat_id, f"🗑 Очищено {count} сообщений")


def cmd_ban(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Забанить пользователя"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /ban [ID] [причина]")
        return
    
    try:
        target_id = int(args[0])
        reason = ' '.join(args[1:]) if len(args) > 1 else 'Не указана'
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    # Проверка прав
    target_role = bot.get_user_role(target_id, chat_id)
    user_role = bot.get_user_role(user_id, chat_id)
    
    if has_permission(target_role, user_role):
        bot.send_message(chat_id, "❌ Нельзя забанить пользователя с равными или большими правами")
        return
    
    # Добавление бана
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO bans (user_id, chat_id, moderator_id, reason, active)
        VALUES (?, ?, ?, ?, 1)
    """, (target_id, chat_id, user_id, reason))
    conn.commit()
    conn.close()
    
    # Исключение из беседы
    try:
        bot.api.messages.removeChatUser(
            chat_id=chat_id,
            user_id=target_id
        )
    except:
        pass
    
    bot.send_message(chat_id, f"🚫 Пользователь [id{target_id}|пользователь] забанен\nПричина: {reason}")


def cmd_unban(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Разбанить пользователя"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /unban [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE bans 
        SET active = 0 
        WHERE user_id = ? AND chat_id = ? AND active = 1
    """, (target_id, chat_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Пользователь [id{target_id}|пользователь] разбанен")


def cmd_addmoder(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать модератора"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /addmoder [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.set_user_role(target_id, chat_id, 'moderator')
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выданы права модератора")


def cmd_removerole(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Забрать роль"""
    if len(args) < 2:
        bot.send_message(chat_id, "❌ Использование: /removerole [ID] [роль]")
        return
    
    try:
        target_id = int(args[0])
        role = args[1].lower()
    except ValueError:
        bot.send_message(chat_id, "❌ Неверные параметры")
        return
    
    bot.db.remove_user_role(target_id, chat_id, role)
    bot.send_message(chat_id, f"✅ Роль {role} удалена у пользователя [id{target_id}|пользователя]")


def cmd_staff(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Показать пользователей с ролями"""
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    
    # Получить владельца
    chat = bot.db.get_chat(chat_id)
    owner_id = chat.get('owner_id') if chat else None
    
    staff_text = "👥 Пользователи с ролями:\n\n"
    
    if owner_id:
        user = bot.db.get_user(owner_id)
        nickname = user.get('nickname', '') if user else ''
        name = f"{nickname} " if nickname else ""
        staff_text += f"👑 Владелец беседы — [id{owner_id}|{name}]\n\n"
    else:
        staff_text += "👑 Владелец беседы — Отсутствует\n\n"
    
    # Получить роли по приоритету
    roles_order = ['special_admin', 'deputy_special_admin', 'senior_admin', 'admin', 'senior_moderator', 'moderator']
    role_names = {
        'special_admin': 'Спец. администраторы',
        'deputy_special_admin': 'Зам.спец администратора',
        'senior_admin': 'Старшие администраторы',
        'admin': 'Администраторы',
        'senior_moderator': 'Старшие модераторы',
        'moderator': 'Модераторы'
    }
    
    for role in roles_order:
        cursor.execute("""
            SELECT user_id FROM user_roles 
            WHERE chat_id = ? AND role = ?
        """, (chat_id, role))
        users = cursor.fetchall()
        
        if users:
            staff_text += f"{role_names[role]}:\n"
            for user_row in users:
                uid = user_row['user_id']
                user = bot.db.get_user(uid)
                nickname = user.get('nickname', '') if user else ''
                name = f"{nickname} " if nickname else ""
                staff_text += f"• [id{uid}|{name}]\n"
            staff_text += "\n"
        else:
            staff_text += f"{role_names[role]}:\nОтсутствуют\n\n"
    
    conn.close()
    bot.send_message(chat_id, staff_text)

