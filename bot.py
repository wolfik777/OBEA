"""Основной класс бота"""
import json
import re
from typing import Optional, Dict, Callable
from vk_api import VkApi
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from database import Database
from utils.roles import has_permission, get_role_name, ROLES_HIERARCHY
import commands.user as user_commands
import commands.moderator as moderator_commands
import commands.admin as admin_commands


class Bot:
    """Основной класс бота"""
    
    def __init__(self, config_path: str = "config.json"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.vk = VkApi(token=self.config['token'])
        self.api = self.vk.get_api()
        self.longpoll = VkBotLongPoll(self.vk, self.config['group_id'])
        self.db = Database(self.config.get('database', 'bot.db'))
        
        # Регистрация команд
        self.commands = {}
        self.register_commands()
    
    def register_commands(self):
        """Регистрация всех команд"""
        # Команды пользователей
        self.register_command('help', user_commands.cmd_help, 'user')
        self.register_command('info', user_commands.cmd_info, 'user')
        self.register_command('правила', user_commands.cmd_rules, 'user')
        self.register_command('правилабота', user_commands.cmd_bot_rules, 'user')
        self.register_command('infobot', user_commands.cmd_bot_info, 'user')
        self.register_command('stats', user_commands.cmd_stats, 'user')
        self.register_command('getid', user_commands.cmd_getid, 'user')
        self.register_command('q', user_commands.cmd_leave, 'user')
        self.register_command('приз', user_commands.cmd_daily, 'user')
        self.register_command('баланс', user_commands.cmd_balance, 'user')
        self.register_command('дуэль', user_commands.cmd_duel, 'user')
        self.register_command('передать', user_commands.cmd_transfer, 'user')
        self.register_command('топ', user_commands.cmd_top, 'user')
        self.register_command('положить', user_commands.cmd_deposit, 'user')
        self.register_command('снять', user_commands.cmd_withdraw, 'user')
        self.register_command('благо', user_commands.cmd_charity, 'user')
        self.register_command('топблаго', user_commands.cmd_top_charity, 'user')
        self.register_command('buyvip', user_commands.cmd_buy_vip, 'user')
        self.register_command('промо', user_commands.cmd_promo, 'user')
        self.register_command('открытьдепозит', user_commands.cmd_open_deposit, 'user')
        self.register_command('закрытьдепозит', user_commands.cmd_close_deposit, 'user')
        self.register_command('казино', user_commands.cmd_casino, 'user')
        self.register_command('promo', user_commands.cmd_activate_promo, 'user')
        self.register_command('promolist', user_commands.cmd_promo_list, 'user')
        
        # Команды модераторов
        self.register_command('setnick', moderator_commands.cmd_setnick, 'moderator')
        self.register_command('removenick', moderator_commands.cmd_removenick, 'moderator')
        self.register_command('getnick', moderator_commands.cmd_getnick, 'moderator')
        self.register_command('kick', moderator_commands.cmd_kick, 'moderator')
        self.register_command('warn', moderator_commands.cmd_warn, 'moderator')
        self.register_command('unwarn', moderator_commands.cmd_unwarn, 'moderator')
        self.register_command('getwarn', moderator_commands.cmd_getwarn, 'moderator')
        self.register_command('mute', moderator_commands.cmd_mute, 'moderator')
        self.register_command('unmute', moderator_commands.cmd_unmute, 'moderator')
        self.register_command('clear', moderator_commands.cmd_clear, 'moderator')
        self.register_command('staff', moderator_commands.cmd_staff, 'user')
        
        # Команды старших модераторов
        self.register_command('ban', moderator_commands.cmd_ban, 'senior_moderator')
        self.register_command('unban', moderator_commands.cmd_unban, 'senior_moderator')
        self.register_command('addmoder', moderator_commands.cmd_addmoder, 'senior_moderator')
        self.register_command('removerole', moderator_commands.cmd_removerole, 'senior_moderator')
        
        # Команды администраторов
        self.register_command('addsenmoder', admin_commands.cmd_addsenmoder, 'admin')
        self.register_command('addadmin', admin_commands.cmd_addadmin, 'senior_admin')
        self.register_command('addsenadmin', admin_commands.cmd_addsenadmin, 'deputy_special_admin')
        self.register_command('addsa', admin_commands.cmd_addsa, 'owner')
        self.register_command('addzsa', admin_commands.cmd_addzsa, 'special_admin')
        self.register_command('adddirector', admin_commands.cmd_adddirector, 'developer')
        self.register_command('adddev', admin_commands.cmd_adddev, 'special_director')
        self.register_command('createpromo', admin_commands.cmd_createpromo, 'developer')
        self.register_command('give', admin_commands.cmd_give, 'developer')
        self.register_command('resetmoney', admin_commands.cmd_resetmoney, 'developer')
    
    def register_command(self, command: str, handler: Callable, required_role: str = 'user'):
        """Зарегистрировать команду"""
        self.commands[command.lower()] = {
            'handler': handler,
            'role': required_role
        }
    
    def get_user_role(self, user_id: int, chat_id: int) -> str:
        """Получить роль пользователя"""
        # Проверка глобальных администраторов
        if user_id in self.config.get('admin_ids', []):
            return 'developer'
        
        role = self.db.get_user_role(user_id, chat_id)
        if role:
            return role
        
        # Проверка владельца чата
        chat = self.db.get_chat(chat_id)
        if chat and chat.get('owner_id') == user_id:
            return 'owner'
        
        return 'user'
    
    def parse_message(self, text: str) -> tuple:
        """Парсинг сообщения на команду и аргументы"""
        text = text.strip()
        if not text.startswith('/'):
            return None, []
        
        parts = text[1:].split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1].split() if len(parts) > 1 else []
        
        return command, args
    
    def send_message(self, chat_id: int, message: str, keyboard: Optional[Dict] = None):
        """Отправить сообщение в чат"""
        self.api.messages.send(
            peer_id=2000000000 + chat_id,
            message=message,
            keyboard=json.dumps(keyboard) if keyboard else None,
            random_id=0
        )
    
    def run(self):
        """Запустить бота"""
        print("Бот запущен и готов к работе!")
        
        for event in self.longpoll.listen():
            if event.type == VkBotEventType.MESSAGE_NEW:
                self.handle_message(event)
    
    def handle_message(self, event):
        """Обработка сообщения"""
        message = event.message
        text = message.get('text', '')
        user_id = message.get('from_id')
        peer_id = message.get('peer_id')
        payload = message.get('payload')
        
        # Только сообщения из бесед
        if peer_id < 2000000000:
            return
        
        chat_id = peer_id - 2000000000
        
        # Создать пользователя и чат если их нет
        self.db.create_user(user_id)
        self.db.create_chat(chat_id)
        
        # Обработка нажатий на кнопки
        if payload:
            try:
                import json
                payload_data = json.loads(payload)
                if 'duel_id' in payload_data:
                    self.handle_duel_join(user_id, chat_id, payload_data['duel_id'])
                    return
            except:
                pass
        
        # Парсинг команды
        command, args = self.parse_message(text)
        
        if not command:
            return
        
        # Получить роль пользователя
        user_role = self.get_user_role(user_id, chat_id)
        
        # Проверка команды
        if command not in self.commands:
            if command == 'help':
                self.send_message(chat_id, "Используйте /help для просмотра команд")
            return
        
        cmd_info = self.commands[command]
        required_role = cmd_info['role']
        
        # Проверка прав
        if not has_permission(user_role, required_role):
            self.send_message(chat_id, "❌ У вас нет прав для выполнения этой команды")
            return
        
        # Выполнение команды
        try:
            cmd_info['handler'](self, user_id, chat_id, args, message)
        except Exception as e:
            print(f"Ошибка при выполнении команды {command}: {e}")
            import traceback
            traceback.print_exc()
            self.send_message(chat_id, "❌ Произошла ошибка при выполнении команды")
    
    def handle_duel_join(self, user_id: int, chat_id: int, duel_id: int):
        """Обработка вступления в дуэль"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Получить дуэль
        cursor.execute("SELECT * FROM duels WHERE id = ? AND active = 1", (duel_id,))
        duel = cursor.fetchone()
        
        if not duel:
            conn.close()
            self.send_message(chat_id, "❌ Дуэль не найдена или уже завершена")
            return
        
        if duel['chat_id'] != chat_id:
            conn.close()
            self.send_message(chat_id, "❌ Эта дуэль из другой беседы")
            return
        
        if duel['creator_id'] == user_id:
            conn.close()
            self.send_message(chat_id, "❌ Вы не можете вступить в свою дуэль")
            return
        
        # Проверка баланса
        user = self.db.get_user(user_id)
        if not user or user.get('balance', 0) < duel['bet']:
            conn.close()
            self.send_message(chat_id, "❌ Недостаточно средств для участия в дуэли")
            return
        
        # Списание средств
        self.db.update_user_balance(user_id, -duel['bet'])
        
        # Результат дуэли
        from utils.economy import duel_result
        creator_won = duel_result()
        
        if creator_won:
            winner_id = duel['creator_id']
            loser_id = user_id
        else:
            winner_id = user_id
            loser_id = duel['creator_id']
        
        # Выдача выигрыша
        winnings = duel['bet'] * 2
        self.db.update_user_balance(winner_id, winnings)
        
        # Обновление статистики
        cursor.execute("UPDATE users SET duels_won = duels_won + 1, total_won = total_won + ? WHERE user_id = ?", 
                      (duel['bet'], winner_id))
        cursor.execute("UPDATE users SET duels_lost = duels_lost + 1, total_lost = total_lost + ? WHERE user_id = ?", 
                      (duel['bet'], loser_id))
        
        # Закрытие дуэли
        cursor.execute("UPDATE duels SET active = 0 WHERE id = ?", (duel_id,))
        conn.commit()
        conn.close()
        
        self.send_message(chat_id, f"⚔️ Дуэль завершена!\n🏆 Победитель: [id{winner_id}|пользователь]\n💰 Выигрыш: {winnings:,}$".replace(",", "."))

