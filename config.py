import os
from dotenv import load_dotenv
from database import Database  # Добавляем импорт

load_dotenv()

TOKEN = os.getenv('BOT_TOKEN')
if not TOKEN:
    raise ValueError('BOT_TOKEN не найден в .env файле!')

# Инициализация базы данных
db = Database()

# Словарь состояний пользователей для бота
user_states = {}

# Наборы слов для разных уровней сложности
WORD_SETS = {
    '🌱 Начальный': {
        'words': [
            {'english': 'hello', 'russian': 'привет'},
            {'english': 'house', 'russian': 'дом'},
            {'english': 'book', 'russian': 'книга'},
            {'english': 'water', 'russian': 'вода'},
            {'english': 'friend', 'russian': 'друг'},
            {'english': 'school', 'russian': 'школа'},
            {'english': 'family', 'russian': 'семья'},
            {'english': 'city', 'russian': 'город'},
            {'english': 'food', 'russian': 'еда'},
            {'english': 'time', 'russian': 'время'}
        ]
    },
    '🎯 Средний': {
        'words': [
            {'english': 'environment', 'russian': 'окружающая среда'},
            {'english': 'knowledge', 'russian': 'знание'},
            {'english': 'opportunity', 'russian': 'возможность'},
            {'english': 'development', 'russian': 'развитие'},
            {'english': 'technology', 'russian': 'технология'},
            {'english': 'education', 'russian': 'образование'},
            {'english': 'government', 'russian': 'правительство'},
            {'english': 'population', 'russian': 'население'},
            {'english': 'experience', 'russian': 'опыт'},
            {'english': 'information', 'russian': 'информация'}
        ]
    },
    '🚀 Профи': {
        'words': [
            {'english': 'accommodate', 'russian': 'приспосабливать'},
            {'english': 'benevolent', 'russian': 'благожелательный'},
            {'english': 'connoisseur', 'russian': 'знаток'},
            {'english': 'diligent', 'russian': 'усердный'},
            {'english': 'ephemeral', 'russian': 'мимолетный'},
            {'english': 'fastidious', 'russian': 'привередливый'},
            {'english': 'gregarious', 'russian': 'общительный'},
            {'english': 'hierarchy', 'russian': 'иерархия'},
            {'english': 'idiosyncrasy', 'russian': 'особенность'},
            {'english': 'juxtaposition', 'russian': 'сопоставление'}
        ]
    }
}
