from flask import Flask, render_template, request, redirect, url_for, flash, session
from dotenv import load_dotenv
import os
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from database import Database  # Импортируем новый класс Database

app = Flask(__name__)
app.secret_key = os.getenv("SECRET", "BOT_TOKEN")

# Инициализация единой базы данных для всего проекта
db = Database()

# Данные о подписках для отображения на сайте
subscriptions = [
    {"name": "Стандарт", "price": 99, "period": "месяц"},
    {"name": "Про", "price": 149, "period": "месяц"},
    {"name": "Премиум", "price": 199, "period": "месяц"},
]

@app.route("/")
def home():
    """Главная страница сайта"""
    username = session.get('username')
    return render_template("home.html", subscriptions=subscriptions, username=username)

@app.route("/pricing")
def pricing():
    """Страница с тарифами и подписками"""
    return render_template("pricing.html", subscriptions=subscriptions)

@app.route("/login", methods=['GET', 'POST'])
def login():
    """Обработка входа пользователя с использованием Database класса"""
    if request.method == 'POST':
        login_input = request.form.get('username')
        password = request.form.get('password')
        
        # Аутентификация через Database класс
        auth_result = db.authenticate_user(login_input, password)
        
        if auth_result["authenticated"]:
            session['user_id'] = auth_result["user_id"]
            session['username'] = auth_result["username"]
            flash('Вы успешно вошли!', 'success')
            return redirect(url_for('home'))
        else:
            flash(auth_result["message"], 'error')
    
    return render_template("login.html")

@app.route("/register", methods=['GET', 'POST'])
def register():
    """Обработка регистрации нового пользователя с использованием Database класса"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')
        
        # Проверка совпадения паролей
        if password != password_confirm:
            flash('Пароли не совпадают', 'error')
            return redirect(url_for('register'))
        
        # Проверка существования пользователя через Database класс
        user_check = db.user_exists(username=username, email=email)
        if user_check["exists"]:
            flash(user_check["message"], 'error')
            return redirect(url_for('register'))
        
        # Создание пользователя через Database класс
        result = db.create_user(username, email, password)
        if result["success"]:
            session['user_id'] = result["user_id"]
            session['username'] = username
            flash('Регистрация успешна!', 'success')
            return redirect(url_for('home'))
        else:
            flash(result["error"], 'error')
    
    return render_template("register.html")

@app.route("/logout")
def logout():
    """Выход пользователя из системы"""
    session.clear()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('home'))

@app.route("/dashboard")
def dashboard():
    """Личный кабинет пользователя (требует аутентификации)"""
    if 'user_id' not in session:
        flash('Сначала войдите в систему', 'error')
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    username = session['username']
    
    # Получение данных пользователя и статистики
    user_profile = db.get_user_profile(user_id)
    user_stats = db.get_user_stats(user_id)
    
    return render_template("dashboard.html", 
                         username=username,
                         user_profile=user_profile,
                         user_stats=user_stats)

# Константы для временной скидки
DISCOUNT_START_TIME = datetime.now()
DISCOUNT_END_TIME = DISCOUNT_START_TIME + timedelta(hours=1)

@app.context_processor
def inject_discount():
    """
    Контекстный процессор для передачи данных о скидке во все шаблоны.
    Отслеживает оставшееся время скидки и рассчитывает цены.
    """
    now = datetime.now()
    time_left = DISCOUNT_END_TIME - now
    
    # Расчет оставшегося времени скидки
    if time_left.total_seconds() > 0:
        discount_active = True
        hours_left = time_left.seconds // 3600
        minutes_left = (time_left.seconds % 3600) // 60
        seconds_left = time_left.seconds % 60
    else:
        discount_active = False
        hours_left = minutes_left = seconds_left = 0
    
    # Словари цен для отображения в шаблонах
    discount_prices = {
        "Стандарт": 49,
        "Про": 99,
        "Премиум": 129
    }
    
    original_prices = {
        "Стандарт": 99,
        "Про": 149,
        "Премиум": 199
    }
    
    return {
        'discount_active': discount_active,
        'hours_left': hours_left,
        'minutes_left': minutes_left,
        'seconds_left': seconds_left,
        'discount_prices': discount_prices,
        'original_prices': original_prices,
    }

if __name__ == "__main__":
    app.run(debug=True)