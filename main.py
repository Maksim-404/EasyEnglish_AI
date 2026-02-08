import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart

# Импортируем новые компоненты
from config import TOKEN, user_states, WORD_SETS
from handlers import (
    start_command, handle_name_input, handle_level_selection,
    mark_word_learned, next_word, finish_learning
)


# Инициализация бота и диспетчера
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Регистрация обработчиков сообщений
dp.message.register(start_command, CommandStart())

# Обработка состояния ожидания имени пользователя
dp.message.register(handle_name_input, F.text, 
                   lambda message: message.from_user.id in user_states and 
                   user_states[message.from_user.id] == 'waiting_name')

# Обработка состояния ожидания выбора уровня
dp.message.register(handle_level_selection, F.text, 
                   lambda message: message.from_user.id in user_states and 
                   user_states[message.from_user.id] == 'waiting_level')

# Обработка текстовых команд от кнопок
dp.message.register(mark_word_learned, F.text == '✅ Выучил')
dp.message.register(next_word, F.text == '⏭️ Следующее')
dp.message.register(finish_learning, F.text == '🔚 Завершить')

async def main():
    """
    Основная асинхронная функция для запуска бота.
    Обрабатывает запуск, остановку и ошибки.
    """
    # База данных уже инициализирована при создании объекта Database
    print('🚀 Easy English запущен и готов к работе!')
    try:
        await dp.start_polling(bot) 
    except KeyboardInterrupt:
        print('\n🛑 Easy English остановлен пользователем.')
    except Exception as e:
        print(f'\n❌ Произошла ошибка: {e}')
    finally:
        # Закрытие сессии бота при завершении работы
        await bot.session.close()
        print('👋 До скорой встречи!')

if __name__ == '__main__':
    try:
        # Запуск асинхронного приложения
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\n🛑 Бот остановлен.')