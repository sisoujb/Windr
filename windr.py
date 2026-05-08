import telebot
from telebot import types
import requests

# --- CONFIGURATION ---
TOKEN = "8732759995:AAF5wlNmpOACftBs4CxfGJQskQrMOq0Ox4U"
API_SERVER = "https://windir.onrender.com"
ADMIN_PASSWORD = "RODRI RODRI2019"  # The password from your video

bot = telebot.TeleBot(TOKEN)

# User session to check if authorized
authorized_users = set()

# --- KEYBOARDS ---
def main_menu():
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.add(types.KeyboardButton("🛍️ Buy keys"), types.KeyboardButton("👤 Account"))
    markup.add(types.KeyboardButton("🚀 Log out"), types.KeyboardButton("🛠️ Manage"))
    markup.add(types.KeyboardButton("📦 Stock"))
    return markup

def manage_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔒 Manage accounts", callback_data="manage_acc"))
    markup.add(types.InlineKeyboardButton("🔍 Look at purchases", callback_data="look_purchases"))
    markup.add(types.InlineKeyboardButton("📢 Broadcast", callback_data="broadcast"))
    return markup

# --- HANDLERS ---

@bot.message_handler(commands=['start', 'login'])
def welcome(message):
    if message.chat.id in authorized_users:
        bot.send_message(message.chat.id, "Welcome back!", reply_markup=main_menu())
    else:
        bot.send_message(message.chat.id, "🔐 Enter the credentials provided by the administrator in the following format:\n\nLOGIN\nPASSWORD")

@bot.message_handler(func=lambda message: message.chat.id not in authorized_users)
def handle_login(message):
    if message.text == ADMIN_PASSWORD:
        authorized_users.add(message.chat.id)
        bot.send_message(message.chat.id, "✅ You have been successfully authorized!", reply_markup=main_menu())
    else:
        bot.send_message(message.chat.id, "❌ Invalid Credentials. Try again.")

@bot.message_handler(func=lambda message: message.text == "🚀 Log out")
def logout(message):
    if message.chat.id in authorized_users:
        authorized_users.remove(message.chat.id)
        bot.send_message(message.chat.id, "👋 You have successfully logged out!", reply_markup=types.ReplyKeyboardRemove())

@bot.message_handler(func=lambda message: message.text == "🛠️ Manage")
def show_manage(message):
    bot.send_message(message.chat.id, "🔧 Choose action:", reply_markup=manage_menu())

@bot.message_handler(func=lambda message: message.text == "🛍️ Buy keys")
def buy_keys(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("FLUORITE IOS", callback_data="cat_fluorite"))
    markup.add(types.InlineKeyboardButton("ACCOUNT FREE FIRE 🔥", callback_data="cat_ff"))
    bot.send_message(message.chat.id, "📋 Choose a category:", reply_markup=markup)

# --- API INTEGRATION ---
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    # This sends the button click to your API server
    try:
        response = requests.post(API_SERVER, json={
            "user_id": call.from_user.id,
            "action": call.data
        })
        bot.answer_callback_query(call.id, "Request sent to server")
        if response.status_code == 200:
            bot.send_message(call.message.chat.id, f"Server Response: {response.text}")
    except:
        bot.answer_callback_query(call.id, "Server Connection Error")

if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling()
