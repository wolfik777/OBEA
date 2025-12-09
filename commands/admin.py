"""Команды администраторов"""
from database import Database
from utils.roles import get_role_name


def cmd_addsenmoder(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать старшего модератора"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /addsenmoder [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.set_user_role(target_id, chat_id, 'senior_moderator')
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выданы права старшего модератора")


def cmd_addadmin(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать администратора"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /addadmin [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.set_user_role(target_id, chat_id, 'admin')
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выданы права администратора")


def cmd_addsenadmin(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать старшего администратора"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /addsenadmin [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.set_user_role(target_id, chat_id, 'senior_admin')
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выданы права старшего администратора")


def cmd_addsa(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать спец. администратора"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /addsa [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.set_user_role(target_id, chat_id, 'special_admin')
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выданы права спец. администратора")


def cmd_addzsa(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать зам. спец. администратора"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /addzsa [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.set_user_role(target_id, chat_id, 'deputy_special_admin')
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выданы права зам. спец. администратора")


def cmd_adddirector(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать специального руководителя"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /adddirector [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.set_user_role(target_id, chat_id, 'special_director')
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выданы права специального руководителя")


def cmd_adddev(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать разработчика"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /adddev [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.set_user_role(target_id, chat_id, 'developer')
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выданы права разработчика")


def cmd_createpromo(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Создать промо-код"""
    if len(args) < 2:
        bot.send_message(chat_id, "❌ Использование: /createpromo [код] [награда] [использований]")
        return
    
    try:
        code = args[0].upper()
        reward = int(args[1])
        uses = int(args[2]) if len(args) > 2 else 1
    except ValueError:
        bot.send_message(chat_id, "❌ Неверные параметры")
        return
    
    if reward <= 0 or uses <= 0:
        bot.send_message(chat_id, "❌ Параметры должны быть положительными")
        return
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    
    # Проверка существования промо-кода
    cursor.execute("SELECT * FROM promo_codes WHERE code = ?", (code,))
    if cursor.fetchone():
        conn.close()
        bot.send_message(chat_id, "❌ Промо-код уже существует")
        return
    
    # Создание промо-кода
    cursor.execute("""
        INSERT INTO promo_codes (code, reward, uses_left, created_by)
        VALUES (?, ?, ?, ?)
    """, (code, reward, uses, user_id))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Промо-код создан:\nКод: {code}\nНаграда: {reward:,}$\nИспользований: {uses}".replace(",", "."))


def cmd_give(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Выдать монеты"""
    if len(args) < 2:
        bot.send_message(chat_id, "❌ Использование: /give [ID] [сумма]")
        return
    
    try:
        target_id = int(args[0])
        amount = int(args[1])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверные параметры")
        return
    
    if not bot.db.get_user(target_id):
        bot.db.create_user(target_id)
    
    bot.db.update_user_balance(target_id, amount)
    bot.send_message(chat_id, f"✅ Пользователю [id{target_id}|пользователю] выдано {amount:,}$".replace(",", "."))


def cmd_resetmoney(bot, user_id: int, chat_id: int, args: list, message: dict):
    """Обнулить баланс"""
    if not args:
        bot.send_message(chat_id, "❌ Использование: /resetmoney [ID]")
        return
    
    try:
        target_id = int(args[0])
    except ValueError:
        bot.send_message(chat_id, "❌ Неверный ID")
        return
    
    user = bot.db.get_user(target_id)
    if not user:
        bot.send_message(chat_id, "❌ Пользователь не найден")
        return
    
    conn = bot.db.get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET balance = 0 WHERE user_id = ?", (target_id,))
    conn.commit()
    conn.close()
    
    bot.send_message(chat_id, f"✅ Баланс пользователя [id{target_id}|пользователя] обнулен")

