# from flask import Flask, request, jsonify
# import requests
# import os

# app = Flask(__name__)

# # Замените на токен своего бота и ID чата
# BOT_TOKEN = os.environ.get("7369277499:AAFT-sbPbCWJh15kCjvFwTMycuVamKGcFic") #Получаем значение из переменной окружения
# CHAT_ID = os.environ.get("CHAT_ID") #Получаем значение из переменной окружения

# @app.route('/send_telegram', methods=['POST'])
# def send_telegram():
#     data = request.get_json()
#     message = data['message']

#     url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
#     payload = {
#         "chat_id": CHAT_ID,
#         "text": message
#     }

#     try:
#         response = requests.post(url, json=payload)
#         response.raise_for_status()  # Raises HTTPError for bad responses (4xx or 5xx)
#         return jsonify({'status': 'success'}), 200
#     except requests.exceptions.RequestException as e:
#         print(f"Ошибка при отправке сообщения: {e}")
#         return jsonify({'status': 'error', 'message': str(e)}), 500

# if __name__ == '__main__':
#     app.run(debug=True)


# написание тг бота с минимальными командами


import sqlite3
from telegram import Update
from telegram.ext import Updater, CommandHandler, CallbackContext

# Функция для подключения к базе данных и создания таблицы
def create_connection():
    conn = sqlite3.connect('users.db')
    return conn

def create_table():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            username TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Функция для добавления пользователя в базу
def add_user(user_id, username):
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO users (user_id, username) VALUES (?, ?)
        ''', (user_id, username))
        conn.commit()
    except sqlite3.IntegrityError:
        pass  # Пользователь уже существует
    conn.close()

# Обработчик команды /start
def start(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    username = update.effective_user.username

    add_user(user_id, username)
    update.message.reply_text(f'Привет, {username}! Вы добавлены в базу данных.')

# Обработчик команды /users
def list_users(update: Update, context: CallbackContext):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    conn.close()

    if users:
        user_list = "\n".join([f"{user[1]} ({user[0]})" for user in users])  # id и username
        update.message.reply_text(f'Список пользователей:\n{user_list}')
    else:
        update.message.reply_text('Пользователи не найдены.')

# Основная функция
def main():
    create_table()  # Создаем таблицу

    updater = Updater("YOUR_TOKEN_HERE")
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("users", list_users))

    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()