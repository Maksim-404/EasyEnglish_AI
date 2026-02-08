import sqlite3
from werkzeug.security import check_password_hash, generate_password_hash
import secrets
from typing import Optional, Dict, Any, Tuple, List


class Database:
    """
    Класс для работы с базой данных проекта Easy English.
    Обеспечивает взаимодействие с SQLite базой данных для управления пользователями,
    подписками и статистикой обучения.
    """
    
    def __init__(self, db_name: str = "easy_english.db"):
        """
        Инициализация подключения к базе данных.
        
        Args:
            db_name: Имя файла базы данных
        """
        self.db_name = db_name
        self.create_tables()
    
    def get_connection(self) -> sqlite3.Connection:
        """
        Создание и возвращение подключения к базе данных.
        
        Returns:
            sqlite3.Connection: Объект подключения к базе данных
        """
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row  # Возвращает строки как словари
        return conn
    
    def create_tables(self):
        """
        Создание всех необходимых таблиц в базе данных, если они не существуют.
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                subscription TEXT DEFAULT 'free',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                telegram_id INTEGER UNIQUE DEFAULT NULL,
                telegram_token TEXT UNIQUE DEFAULT NULL,
                last_login TIMESTAMP DEFAULT NULL
            )
        ''')
        
        # Таблица подписок пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subscription_type TEXT NOT NULL,
                start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_date TIMESTAMP,
                price_paid INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Таблица статистики обучения
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date DATE NOT NULL,
                words_learned INTEGER DEFAULT 0,
                lessons_completed INTEGER DEFAULT 0,
                streak_days INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id),
                UNIQUE(user_id, date)
            )
        ''')
        
        # Таблица выученных слов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learned_words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                english_word TEXT NOT NULL,
                russian_translation TEXT NOT NULL,
                level TEXT NOT NULL,
                learned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                review_count INTEGER DEFAULT 0,
                last_reviewed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                UNIQUE(user_id, english_word)
            )
        ''')
        
        # Таблица активных сессий обучения
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                session_end TIMESTAMP,
                level TEXT NOT NULL,
                words_covered INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def user_exists(self, username: str = None, email: str = None) -> Dict[str, Any]:
        """
        Проверка существования пользователя в базе данных.
        
        Args:
            username: Имя пользователя для проверки
            email: Email для проверки
            
        Returns:
            Словарь с информацией о существовании пользователя
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if username:
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            user_by_username = cursor.fetchone()
        else:
            user_by_username = None
        
        if email:
            cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
            user_by_email = cursor.fetchone()
        else:
            user_by_email = None
        
        conn.close()
        
        if user_by_username:
            return {
                "exists": True,
                "field": "username",
                "message": "Пользователь с таким именем уже существует"
            }
        elif user_by_email:
            return {
                "exists": True,
                "field": "email",
                "message": "Пользователь с таким email уже существует"
            }
        else:
            return {
                "exists": False,
                "field": None,
                "message": "Пользователь не найден"
            }
    
    def create_user(self, username: str, email: str, password: str) -> Dict[str, Any]:
        """
        Создание нового пользователя в базе данных.
        
        Args:
            username: Имя пользователя
            email: Email пользователя
            password: Пароль пользователя (будет захеширован)
            
        Returns:
            Словарь с результатом операции
        """
        try:
            password_hash = generate_password_hash(password)
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return {
                "success": True,
                "user_id": user_id,
                "message": "Пользователь успешно создан"
            }
        except sqlite3.IntegrityError as e:
            return {
                "success": False,
                "error": "Пользователь с таким именем или email уже существует",
                "details": str(e)
            }
        except Exception as e:
            return {
                "success": False,
                "error": "Ошибка при создании пользователя",
                "details": str(e)
            }
    
    def authenticate_user(self, login: str, password: str) -> Dict[str, Any]:
        """
        Аутентификация пользователя по логину и паролю.
        
        Args:
            login: Имя пользователя или email
            password: Пароль для проверки
            
        Returns:
            Словарь с результатом аутентификации
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Определяем, является ли login email или именем пользователя
        if "@" in login:
            cursor.execute('''
                SELECT id, username, password_hash FROM users WHERE email = ?
            ''', (login,))
        else:
            cursor.execute('''
                SELECT id, username, password_hash FROM users WHERE username = ?
            ''', (login,))
        
        user_data = cursor.fetchone()
        conn.close()
        
        if not user_data:
            return {
                "authenticated": False,
                "message": "Пользователь не найден"
            }
        
        # Проверка пароля
        if check_password_hash(user_data["password_hash"], password):
            # Обновляем время последнего входа
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
            ''', (user_data["id"],))
            conn.commit()
            conn.close()
            
            return {
                "authenticated": True,
                "user_id": user_data["id"],
                "username": user_data["username"]
            }
        else:
            return {
                "authenticated": False,
                "message": "Неверный пароль"
            }
    
    def get_user_profile(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Получение профиля пользователя по ID.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Словарь с данными профиля или None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email, subscription, created_at, last_login
            FROM users WHERE id = ?
        ''', (user_id,))
        
        user_data = cursor.fetchone()
        conn.close()
        
        if user_data:
            return dict(user_data)
        return None
    
    def update_user_subscription(self, user_id: int, subscription_type: str) -> bool:
        """
        Обновление подписки пользователя.
        
        Args:
            user_id: ID пользователя
            subscription_type: Тип подписки ('free', 'standard', 'pro', 'premium')
            
        Returns:
            True если успешно, False в противном случае
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET subscription = ? WHERE id = ?
            ''', (subscription_type, user_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def add_learned_words(self, user_id: int, words: List[Dict[str, str]]) -> int:
        """
        Добавление выученных слов для пользователя.
        
        Args:
            user_id: ID пользователя
            words: Список словарей с словами (english, russian, level)
            
        Returns:
            Количество добавленных слов
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            added_count = 0
            
            for word in words:
                try:
                    cursor.execute('''
                        INSERT OR IGNORE INTO learned_words 
                        (user_id, english_word, russian_translation, level)
                        VALUES (?, ?, ?, ?)
                    ''', (user_id, word["english"], word["russian"], word.get("level", "unknown")))
                    
                    if cursor.rowcount > 0:
                        added_count += 1
                except:
                    continue
            
            conn.commit()
            
            # Обновляем статистику за сегодня
            cursor.execute('''
                INSERT INTO learning_stats (user_id, date, words_learned)
                VALUES (?, DATE('now'), ?)
                ON CONFLICT(user_id, date) 
                DO UPDATE SET words_learned = words_learned + ?
            ''', (user_id, added_count, added_count))
            
            conn.commit()
            conn.close()
            return added_count
        except Exception:
            return 0
    
    def get_user_stats(self, user_id: int) -> Dict[str, Any]:
        """
        Получение статистики обучения пользователя.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Словарь со статистикой
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Общая статистика
        cursor.execute('''
            SELECT 
                COUNT(*) as total_words,
                COUNT(DISTINCT DATE(learned_at)) as active_days,
                MAX(DATE(learned_at)) as last_activity
            FROM learned_words 
            WHERE user_id = ?
        ''', (user_id,))
        
        stats = cursor.fetchone()
        
        # Статистика по уровням
        cursor.execute('''
            SELECT level, COUNT(*) as count
            FROM learned_words 
            WHERE user_id = ?
            GROUP BY level
        ''', (user_id,))
        
        levels_stats = cursor.fetchall()
        
        # Текущая серия дней
        cursor.execute('''
            SELECT streak_days 
            FROM learning_stats 
            WHERE user_id = ? 
            AND date = DATE('now')
        ''', (user_id,))
        
        streak_data = cursor.fetchone()
        
        conn.close()
        
        result = {
            "total_words_learned": stats["total_words"] if stats else 0,
            "active_days": stats["active_days"] if stats else 0,
            "last_activity": stats["last_activity"] if stats else None,
            "current_streak": streak_data["streak_days"] if streak_data else 0,
            "levels": {row["level"]: row["count"] for row in levels_stats}
        }
        
        return result
    
    def generate_telegram_token(self, user_id: int) -> Optional[str]:
        """
        Генерация токена для привязки Telegram аккаунта.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Сгенерированный токен или None при ошибке
        """
        try:
            token = secrets.token_urlsafe(12)
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET telegram_token = ? WHERE id = ?
            ''', (token, user_id))
            
            conn.commit()
            conn.close()
            return token
        except Exception:
            return None
    
    def link_telegram_account(self, telegram_id: int, token: str) -> Optional[int]:
        """
        Привязка Telegram аккаунта к пользователю по токену.
        
        Args:
            telegram_id: ID Telegram пользователя
            token: Токен для привязки
            
        Returns:
            ID пользователя или None если токен не найден
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Ищем пользователя по токену
        cursor.execute('''
            SELECT id FROM users WHERE telegram_token = ?
        ''', (token,))
        
        user_data = cursor.fetchone()
        
        if user_data:
            user_id = user_data["id"]
            
            # Привязываем Telegram аккаунт
            cursor.execute('''
                UPDATE users 
                SET telegram_id = ?, telegram_token = NULL 
                WHERE id = ?
            ''', (telegram_id, user_id))
            
            conn.commit()
            conn.close()
            return user_id
        
        conn.close()
        return None
    
    def get_user_by_telegram(self, telegram_id: int) -> Optional[Dict[str, Any]]:
        """
        Получение пользователя по ID Telegram.
        
        Args:
            telegram_id: ID Telegram пользователя
            
        Returns:
            Данные пользователя или None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email, subscription 
            FROM users 
            WHERE telegram_id = ?
        ''', (telegram_id,))
        
        user_data = cursor.fetchone()
        conn.close()
        
        if user_data:
            return dict(user_data)
        return None
    
    def start_learning_session(self, user_id: int, level: str) -> int:
        """
        Начало новой сессии обучения.
        
        Args:
            user_id: ID пользователя
            level: Уровень сложности
            
        Returns:
            ID сессии
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO learning_sessions (user_id, level)
                VALUES (?, ?)
            ''', (user_id, level))
            
            session_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return session_id
        except Exception:
            return -1
    
    def end_learning_session(self, session_id: int, words_covered: int) -> bool:
        """
        Завершение сессии обучения.
        
        Args:
            session_id: ID сессии
            words_covered: Количество изученных слов
            
        Returns:
            True если успешно, False в противном случае
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE learning_sessions 
                SET session_end = CURRENT_TIMESTAMP, words_covered = ?
                WHERE id = ?
            ''', (words_covered, session_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def get_recent_sessions(self, user_id: int, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Получение последних сессий обучения пользователя.
        
        Args:
            user_id: ID пользователя
            limit: Количество сессий
            
        Returns:
            Список последних сессий
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, session_start, session_end, level, words_covered
            FROM learning_sessions 
            WHERE user_id = ? 
            ORDER BY session_start DESC 
            LIMIT ?
        ''', (user_id, limit))
        
        sessions = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return sessions
    
    def close(self):
        """
        Закрытие всех соединений с базой данных.
        В SQLite это происходит автоматически, но метод оставлен для совместимости.
        """
        pass