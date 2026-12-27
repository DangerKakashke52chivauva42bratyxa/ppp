
import sqlite3
import telebot
from telebot import types

TOKEN = "8882296156:AAEyAHCh-edmWgtmp7B-Z6IIMMi8WLh-cxE"
WEBAPP_URL = "https://.com"

bot = telebot.TeleBot(TOKEN)


db = sqlite3.connect("shop.db", check_same_thread=False)
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS products(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    name TEXT
)
""")
db.commit()



@bot.message_handler(commands=["start"])
def start(message):
    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True
    )

    markup.add(
        types.KeyboardButton(
            "🛒 Відкрити Mini App",
            web_app=types.WebAppInfo(url=WEBAPP_URL)
        )
    )

    markup.add("📋 Мої покупки", "🗑 Очистити список")

    bot.send_message(
        message.chat.id,
        "Вітаю! Це мій список покупок 🛒",
        reply_markup=markup
    )



@bot.message_handler(func=lambda m: m.text == "📋 Мої покупки")
def show_products(message):
    cursor.execute(
        "SELECT id, name FROM products WHERE user_id = ?",
        (message.from_user.id,)
    )

    rows = cursor.fetchall()

    if not rows:
        bot.send_message(message.chat.id, "Список порожній!")
        return

    text = "🛒 МОЇ ПОКУПКИ:\n\n"

    for row in rows:
        text += f"#{row[0]} — {row[1]}\n"

    bot.send_message(message.chat.id, text)



@bot.message_handler(func=lambda m: m.text == "🗑 Очистити список")
def clear_products(message):
    cursor.execute(
        "DELETE FROM products WHERE user_id = ?",
        (message.from_user.id,)
    )
    db.commit()

    bot.send_message(message.chat.id, "Список очищено! ✅")



@bot.message_handler(commands=["add"])
def add_product(message):
    name = message.text.replace("/add", "", 1).strip()

    if not name:
        bot.send_message(message.chat.id, "Напиши /add Молоко")
        return

    cursor.execute(
        "INSERT INTO products (user_id, name) VALUES (?, ?)",
        (message.from_user.id, name)
    )
    db.commit()

    bot.send_message(
        message.chat.id,
        f"Додано: {name} ✅"
    )



if __name__ == "__main__":
    bot.infinity_polling()