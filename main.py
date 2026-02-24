import telebot
import json
import os
from threading import Timer

# Get token from environment variable (secure!)
TOKEN = os.getenv('BOT_TOKEN')
if not TOKEN:
    raise ValueError("Set BOT_TOKEN environment variable!")

bot = telebot.TeleBot(TOKEN)

DATA_FILE = 'data.json'
owner_id = None
gf_id = None
gf_chat_id = None  # can be DM or group chat

def load_data():
    global owner_id, gf_id, gf_chat_id
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                owner_id = data.get('owner_id')
                gf_id = data.get('gf_id')
                gf_chat_id = data.get('gf_chat_id')
        except:
            pass

def save_data():
    data = {
        'owner_id': owner_id,
        'gf_id': gf_id,
        'gf_chat_id': gf_chat_id
    }
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f)
    except:
        pass

load_data()

@bot.message_handler(commands=['start'])
def welcome(message):
    global owner_id
    if owner_id is None:
        owner_id = message.from_user.id
        save_data()
        bot.reply_to(message, "✅ You are now the owner of this alias bot!")
    if message.from_user.id == owner_id:
        bot.reply_to(message, 
            "👑 Owner commands:\n"
            "/setgf <her_id> - Set your girlfriend's ID\n"
            "/status - Check current settings")
    else:
        bot.reply_to(message, "👋 Hi! This is a private alias bot.")

@bot.message_handler(commands=['myid'])
def myid(message):
    bot.reply_to(message, f"🆔 Your ID:\n`{message.from_user.id}`\nChat ID:\n`{message.chat.id}`", parse_mode='MarkdownV2')

@bot.message_handler(commands=['setgf'])
def set_gf(message):
    global gf_id, gf_chat_id
    if message.from_user.id != owner_id:
        return
    try:
        gf_id = int(message.text.split()[1])
        save_data()
        bot.reply_to(message, f"✅ Girlfriend ID set to {gf_id}\nTell her to message the bot once so I remember the chat.")
    except:
        bot.reply_to(message, "Usage: /setgf 1234567890")

@bot.message_handler(commands=['status'])
def status(message):
    if message.from_user.id != owner_id:
        return
    bot.reply_to(message, f"Owner: {owner_id}\nGF ID: {gf_id}\nLast GF chat: {gf_chat_id}")

def auto_delete(chat_id, msg_id):
    try:
        bot.delete_message(chat_id, msg_id)
    except:
        pass

@bot.message_handler(content_types=['text', 'photo', 'video', 'document', 'audio', 'voice', 'video_note', 'animation', 'sticker', 'contact', 'location', 'venue'])
def relay(message):
    global gf_chat_id
    uid = message.from_user.id

    if gf_id and uid == gf_id:
        # She → You
        gf_chat_id = message.chat.id
        save_data()
        if owner_id:
            try:
                bot.copy_message(owner_id, message.chat.id, message.message_id)
            except Exception as e:
                print("Error GF→You:", e)

    elif owner_id and uid == owner_id:
        # You → Her + auto-delete after 2 min
        if not gf_id or not gf_chat_id:
            bot.reply_to(message, "❌ Set GF ID first and make sure she messaged the bot once.")
            return
        try:
            sent = bot.copy_message(gf_chat_id, message.chat.id, message.message_id)
            Timer(120, auto_delete, args=[gf_chat_id, sent.message_id]).start()
        except Exception as e:
            bot.reply_to(message, f"❌ Send error: {str(e)[:100]}")

print("Alias bot is running...")
bot.infinity_polling(none_stop=True)
