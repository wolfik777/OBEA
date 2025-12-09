"""Система ролей и прав доступа"""
from typing import List

# Иерархия ролей (от меньших к большим)
ROLES_HIERARCHY = [
    "user",
    "moderator",
    "senior_moderator",
    "admin",
    "senior_admin",
    "deputy_special_admin",
    "special_admin",
    "owner",
    "tester",
    "deputy_tester",
    "main_tester",
    "deputy_director",
    "main_deputy_director",
    "special_director",
    "developer"
]

def has_permission(user_role: str, required_role: str) -> bool:
    """Проверить, есть ли у пользователя нужные права"""
    if not user_role or user_role not in ROLES_HIERARCHY:
        return False
    if not required_role or required_role not in ROLES_HIERARCHY:
        return False
    
    user_level = ROLES_HIERARCHY.index(user_role)
    required_level = ROLES_HIERARCHY.index(required_role)
    
    return user_level >= required_level

def get_role_name(role: str) -> str:
    """Получить читаемое название роли"""
    names = {
        "moderator": "Модератор",
        "senior_moderator": "Старший модератор",
        "admin": "Администратор",
        "senior_admin": "Старший администратор",
        "deputy_special_admin": "Зам. спец. администратора",
        "special_admin": "Спец. администратор",
        "owner": "Владелец беседы",
        "tester": "Тестировщик бота",
        "deputy_tester": "Заместитель тестировщика",
        "main_tester": "Главный тестировщик",
        "deputy_director": "Заместитель руководителя",
        "main_deputy_director": "Основной заместитель руководителя",
        "special_director": "Специальный руководитель",
        "developer": "Разработчик бота"
    }
    return names.get(role, role)

