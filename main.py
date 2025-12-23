import telebot
import firebase_admin
from firebase_admin import db, credentials

# --- ၁။ Setup ---
# ဒီနေရာမှာ သင့် Token အသစ်ကို အစားထိုးပါ
BOT_TOKEN = 'သင့်ရဲ့_TOKEN_အသစ်ကိုဒီမှာထည့်ပါ'
DATABASE_URL = 'https://e-wallet-pay-default-rtdb.asia-southeast1.firebasedatabase.app'
ADMIN_ID = 7721551956 

# --- ၂။ Firebase ချိတ်ဆက်မှု ---
try:
    cred = credentials.Certificate("serviceAccount.json")
    firebase_admin.initialize_app(cred, {'databaseURL': DATABASE_URL})
    print("Firebase Connected!")
except Exception as e:
    print(f"Firebase Error: {e}")

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def welcome(message):
    if message.from_user.id == ADMIN_ID:
        bot.reply_to(message, "✅ Admin Connected!\n\nပြင်လိုသော နံပါတ်ရိုက်ပါ:\n/setkpay 09xxx\n/setwave 09xxx\n/setfee 1.5")
    else:
        bot.reply_to(message, f"❌ Access Denied. Your ID: {message.from_user.id}")

@bot.message_handler(commands=['setkpay', 'setwave', 'setaya', 'setfee'])
def update_data(message):
    if message.from_user.id != ADMIN_ID: return
    try:
        parts = message.text.split()
        if len(parts) < 2: return bot.reply_to(message, "⚠️ နမူနာ - /setkpay 09xxx")
        
        key = parts[0][4:] # kpay, wave စသည်
        val = float(parts[1]) if key == 'fee' else parts[1]
        
        db.reference('settings').update({key: val})
        bot.reply_to(message, f"✨ Done! {key} changed to {val}")
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {e}")

print("Bot is starting...")
bot.infinity_polling()
