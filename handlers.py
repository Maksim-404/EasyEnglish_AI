from aiogram import types, F
from aiogram.types import Message
from aiogram.filters import CommandStart

# Импортируем только необходимые данные из config.py
from config import user_states, WORD_SETS
from database import Database  # Импортируем новый Database класс

# Инициализация базы данных
db = Database()

async def start_learning_session(message: Message, level: str):
    """
    Начинает сессию обучения для пользователя.
    Инициализирует состояние пользователя и начинает показ слов.
    """
    user_id = message.from_user.id
    words = WORD_SETS[level]['words']
    
    # Создание состояния пользователя для отслеживания прогресса
    user_states[user_id] = {
        'mode': 'learning_words',
        'level': level,
        'current_word_index': 0,
        'words_learned': 0,
        'session_words': words
    }
    
    await show_current_word(message, user_id)

async def show_current_word(message: Message, user_id: int):
    """
    Отображение текущего слова пользователю с управляющими кнопками.
    """
    user_state = user_states[user_id]
    word_index = user_state['current_word_index']
    words = user_state['session_words']
    current_word = words[word_index]
    
    # Создание клавиатуры с кнопками управления обучением
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text='✅ Выучил')],
            [types.KeyboardButton(text='⏭️ Следующее')],
            [types.KeyboardButton(text='🔚 Завершить')]
        ],
        resize_keyboard=True
    )
    
    await message.answer(
        f'📖 Слово {word_index + 1} из {len(words)}\n\n'
        f'🇬🇧 <b>{current_word["english"]}</b>\n'
        f'🇷🇺 {current_word["russian"]}',
        reply_markup=keyboard,
        parse_mode='HTML'
    )

async def finish_session(message: Message, user_state: dict, words: list, completed: bool):
    """
    Завершение сессии обучения.
    Показывает результаты и сбрасывает состояние пользователя.
    Сохраняет выученные слова в базу данных.
    """
    user_id = message.from_user.id
    
    if completed:
        text = f'🎉 Поздравляю! Ты выучил все {len(words)} слов!\n'
    else:
        text = '🏁 Обучение завершено!\n'
    
    text += f'📊 Выучено слов: {user_state["words_learned"]}/{len(words)}'
    
    # Сохраняем выученные слова в базу данных, если пользователь привязан
    user_data = db.get_user_by_telegram(user_id)
    if user_data and user_state["words_learned"] > 0:
        # Собираем выученные слова
        learned_words = []
        for i in range(user_state["words_learned"]):
            if i < len(words):
                word_data = {
                    "english": words[i]["english"],
                    "russian": words[i]["russian"],
                    "level": user_state["level"]
                }
                learned_words.append(word_data)
        
        # Сохраняем в базу
        db.add_learned_words(user_data["id"], learned_words)
        text += f'\n💾 Сохранено в твой аккаунт!'
    
    await message.answer(text, reply_markup=types.ReplyKeyboardRemove())
    user_states[user_id] = 'ready'

async def start_command(message: Message):
    """
    Обработчик команды /start. Начало взаимодействия с ботом.
    """
    user_id = message.from_user.id
    
    # Проверяем, привязан ли уже Telegram аккаунт
    user_data = db.get_user_by_telegram(user_id)
    
    if user_data:
        # Пользователь уже привязан, можно сразу предложить выбор уровня
        welcome_text = (
            f'👋 С возвращением, {user_data["username"]}!\n\n'
            f'📚 Продолжим изучение английского 🇬🇧\n\n'
            'Выбери уровень для продолжения:'
        )
        
        # Создание клавиатуры для выбора уровня
        levels_keyboard = types.ReplyKeyboardMarkup(
            keyboard=[
                [types.KeyboardButton(text='🌱 Начальный')],
                [types.KeyboardButton(text='🎯 Средний')],
                [types.KeyboardButton(text='🚀 Профи')]
            ],
            resize_keyboard=True
        )
        
        user_states[user_id] = 'waiting_level'
        await message.answer(welcome_text, reply_markup=levels_keyboard, parse_mode='HTML')
    else:
        # Новый пользователь, просим ввести имя
        user_states[user_id] = 'waiting_name'
        welcome_text = (
            '👋 Привет! Я — Easy English, твой личный бот для изучения английского языка 🇬🇧\n\n'
            '📚 Я помогу тебе улучшить английский с любого уровня!\n\n'
            'Как тебя зовут?'
        )
        remove_keyboard = types.ReplyKeyboardRemove()
        await message.answer(welcome_text, reply_markup=remove_keyboard, parse_mode='HTML')

async def handle_name_input(message: Message):
    """
    Обработка ввода имени пользователя с валидацией.
    """
    user_id = message.from_user.id
    user_name = message.text.strip()
    
    # Валидация имени: только буквы, без цифр и символов
    if not user_name.replace(' ', '').isalpha():
        await message.answer('Пожалуйста, введи имя только буквами, без цифр и символов')
        return
    
    if len(user_name) < 2:
        await message.answer('Пожалуйста, введи настоящее имя (минимум 2 буквы)')
        return
    
    # Сохраняем имя во временное состояние
    user_states[user_id] = {
        'waiting_level': True,
        'temp_name': user_name
    }
    
    # Создание клавиатуры для выбора уровня
    levels_keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text='🌱 Начальный')],
            [types.KeyboardButton(text='🎯 Средний')],
            [types.KeyboardButton(text='🚀 Профи')]
        ],
        resize_keyboard=True
    )
    
    await message.answer(
        f'Приятно познакомиться, {user_name}! 🎉\n\n'
        'Теперь выбери свой уровень английского:',
        reply_markup=levels_keyboard
    )

async def handle_level_selection(message: Message):
    """
    Обработка выбора уровня пользователем.
    """
    user_id = message.from_user.id
    level = message.text
    
    # Проверка корректности выбранного уровня
    if level not in WORD_SETS:
        await message.answer('Пожалуйста, выбери уровень из предложенных вариантов')
        return
    
    # Если у пользователя есть временное имя (новый пользователь без привязки)
    user_state = user_states.get(user_id)
    temp_name = None
    
    if isinstance(user_state, dict) and 'temp_name' in user_state:
        temp_name = user_state['temp_name']
        # Можно создать временную запись или просто начать обучение без сохранения
        await message.answer(
            f'Отлично, {temp_name}! Ты выбрал уровень {level}.\n'
            f'Тебе нужно привязать Telegram к аккаунту на сайте, '
            f'чтобы сохранять прогресс.\n'
            f'А пока можешь учить слова:'
        )
    
    # Начинаем сессию обучения
    await start_learning_session(message, level)

async def mark_word_learned(message: Message):
    """
    Обработка кнопки 'Выучил' - отмечает слово как изученное.
    """
    user_id = message.from_user.id
    user_state = user_states.get(user_id)
    
    # Проверка состояния пользователя
    if isinstance(user_state, dict) and user_state.get('mode') == 'learning_words':
        user_state['words_learned'] += 1
        user_state['current_word_index'] += 1
        words = user_state['session_words']
        
        # Проверка завершения всех слов
        if user_state['current_word_index'] >= len(words):
            await finish_session(message, user_state, words, True)
        else:
            await show_current_word(message, user_id)

async def next_word(message: Message):
    """
    Обработка кнопки 'Следующее' - переход к следующему слову.
    """
    user_id = message.from_user.id
    user_state = user_states.get(user_id)
    
    if isinstance(user_state, dict) and user_state.get('mode') == 'learning_words':
        user_state['current_word_index'] += 1
        words = user_state['session_words']
        
        # Проверка завершения всех слов
        if user_state['current_word_index'] >= len(words):
            await finish_session(message, user_state, words, False)
        else:
            await show_current_word(message, user_id)

async def finish_learning(message: Message):
    """
    Обработка кнопки 'Завершить' - досрочное завершение обучения.
    """
    user_id = message.from_user.id
    user_state = user_states.get(user_id)
    
    if isinstance(user_state, dict) and user_state.get('mode') == 'learning_words':
        words = user_state['session_words']
        await finish_session(message, user_state, words, False)