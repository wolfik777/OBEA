"""Точка входа в приложение"""
import sys
from bot import Bot

if __name__ == "__main__":
    try:
        bot = Bot("config.json")
        bot.run()
    except KeyboardInterrupt:
        print("\nБот остановлен")
        sys.exit(0)
    except FileNotFoundError:
        print("❌ Файл config.json не найден!")
        print("Создайте файл config.json на основе config.example.json")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Ошибка при запуске бота: {e}")
        sys.exit(1)

