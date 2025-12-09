"""Модуль для работы с базой данных"""
import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict


class Database:
    """Класс для работы с базой данных SQLite"""
    
    def __init__(self, db_path: str = "bot.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Получить соединение с базой данных"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Инициализация таблиц базы данных"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Пользователи
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                original_id INTEGER,
                nickname TEXT,
                balance INTEGER DEFAULT 0,
                bank_balance INTEGER DEFAULT 0,
                vip_until INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_daily TIMESTAMP,
                duels_won INTEGER DEFAULT 0,
                duels_lost INTEGER DEFAULT 0,
                total_won INTEGER DEFAULT 0,
                total_lost INTEGER DEFAULT 0,
                sent_transfers INTEGER DEFAULT 0,
                received_transfers INTEGER DEFAULT 0,
                charity_sent INTEGER DEFAULT 0,
                deposit_balance INTEGER DEFAULT 0,
                deposit_until INTEGER,
                mute_until INTEGER,
                warns INTEGER DEFAULT 0
            )
        """)
        
        # Чаты
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                chat_id INTEGER PRIMARY KEY,
                owner_id INTEGER,
                title TEXT,
                welcome_text TEXT,
                rules TEXT,
                info TEXT,
                settings TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Роли пользователей в чатах
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_roles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                chat_id INTEGER,
                role TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (chat_id) REFERENCES chats(chat_id),
                UNIQUE(user_id, chat_id, role)
            )
        """)
        
        # Варны
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS warns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                chat_id INTEGER,
                moderator_id INTEGER,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active INTEGER DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (chat_id) REFERENCES chats(chat_id)
            )
        """)
        
        # Баны
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                chat_id INTEGER,
                moderator_id INTEGER,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active INTEGER DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (chat_id) REFERENCES chats(chat_id)
            )
        """)
        
        # Дуэли
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS duels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER,
                creator_id INTEGER,
                bet INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active INTEGER DEFAULT 1,
                FOREIGN KEY (chat_id) REFERENCES chats(chat_id),
                FOREIGN KEY (creator_id) REFERENCES users(user_id)
            )
        """)
        
        # Промо-коды
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS promo_codes (
                code TEXT PRIMARY KEY,
                reward INTEGER,
                uses_left INTEGER,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Активированные промо-коды
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS promo_activations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                promo_code TEXT,
                activated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (promo_code) REFERENCES promo_codes(code)
            )
        """)
        
        conn.commit()
        conn.close()
    
    # Методы для работы с пользователями
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Получить пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def create_user(self, user_id: int, original_id: int = None):
        """Создать пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO users (user_id, original_id)
            VALUES (?, ?)
        """, (user_id, original_id or user_id))
        conn.commit()
        conn.close()
    
    def update_user_balance(self, user_id: int, amount: int):
        """Обновить баланс пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE users SET balance = balance + ? WHERE user_id = ?
        """, (amount, user_id))
        conn.commit()
        conn.close()
    
    def get_user_role(self, user_id: int, chat_id: int) -> Optional[str]:
        """Получить роль пользователя в чате"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT role FROM user_roles 
            WHERE user_id = ? AND chat_id = ?
            ORDER BY CASE role
                WHEN 'owner' THEN 1
                WHEN 'special_admin' THEN 2
                WHEN 'deputy_special_admin' THEN 3
                WHEN 'senior_admin' THEN 4
                WHEN 'admin' THEN 5
                WHEN 'senior_moderator' THEN 6
                WHEN 'moderator' THEN 7
                ELSE 8
            END
            LIMIT 1
        """, (user_id, chat_id))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None
    
    def set_user_role(self, user_id: int, chat_id: int, role: str):
        """Установить роль пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO user_roles (user_id, chat_id, role)
            VALUES (?, ?, ?)
        """, (user_id, chat_id, role))
        conn.commit()
        conn.close()
    
    def remove_user_role(self, user_id: int, chat_id: int, role: str):
        """Удалить роль пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM user_roles 
            WHERE user_id = ? AND chat_id = ? AND role = ?
        """, (user_id, chat_id, role))
        conn.commit()
        conn.close()
    
    def get_chat(self, chat_id: int) -> Optional[Dict]:
        """Получить чат"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM chats WHERE chat_id = ?", (chat_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def create_chat(self, chat_id: int, owner_id: int = None, title: str = ""):
        """Создать чат"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO chats (chat_id, owner_id, title)
            VALUES (?, ?, ?)
        """, (chat_id, owner_id, title))
        conn.commit()
        conn.close()

