import telebot
import firebase_admin
from firebase_admin import db, credentials
import time

# --- ၁။ Setup (သင့် Token အသစ်ကို ထည့်ထားပေးပါတယ်) ---
BOT_TOKEN = '8229707659:AAGwc83TKNFaJ0kacIHYtl0iQ3FHw-ycSEE'
DATABASE_URL = 'https://e-wallet-pay-default-rtdb.asia-southeast1.firebasedatabase.app'
ADMIN_ID = 7721551956 

# --- ၂။ Firebase ချိတ်ဆက်မှု ---
try:
    # serviceAccount.json ဖိုင် GitHub ထဲမှာ ရှိနေရပါမယ်
    cred = credentials.Certificate("serviceAccount.json")
    firebase_admin.initialize_app(cred, {'databaseURL': DATABASE_URL})
    print("Firebase ချိတ်ဆက်မှု အောင်မြင်သည်!")
except Exception as e:
    print(f"Firebase Error: {e}")

bot = telebot.TeleBot(BOT_TOKEN)

# --- ၃။ Bot Command များ ---
@bot.message_handler(commands=['start'])
def welcome(message):
    if message.from_user.id == ADMIN_ID:
        msg = ("✅ **Admin Connected!**\n\n"
               "နံပါတ်ပြင်ရန် အောက်ပါအတိုင်းရိုက်ပါ:\n"
               "• `/setkpay 09xxx` (Kpay ပြင်ရန်)\n"
               "• `/setwave 09xxx` (Wave ပြင်ရန်)\n"
               "• `/setaya 09xxx` (AYA ပြင်ရန်)\n"
               "• `/setfee 1.5` (ဝန်ဆောင်ခ ပြင်ရန်)")
        bot.reply_to(message, msg, parse_mode="Markdown")
    else:
        bot.reply_to(message, f"❌ Access Denied. Your ID: {message.from_user.id}")

@bot.message_handler(commands=['setkpay', 'setwave', 'setaya', 'setfee'])
def update_data(message):
    if message.from_user.id != ADMIN_ID: return
    try:
        parts = message.text.split()
        if len(parts) < 2: 
            return bot.reply_to(message, "⚠️ အသုံးပြုပုံ - `/setkpay 09xxx`", parse_mode="Markdown")
        
        command = parts[0][4:] # /setkpay -> kpay
        new_val = parts[1]
        
        # fee ဆိုလျှင် ကိန်းဂဏန်းအဖြစ် ပြောင်းလဲခြင်း
        final_val = float(new_val) if command == 'fee' else new_val
        
        # Firebase Database Update လုပ်ခြင်း
        db.reference('settings').update({command: final_val})
        bot.reply_to(message, f"✅ **Success!**\n{command.upper()} ကို `{new_val}` သို့ ပြောင်းလိုက်ပါပြီ။", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")

# --- ၄။ Bot ကို အမြဲတမ်း Run ထားခြင်း ---
print("Bot is running...")
while True:
    try:
        bot.polling(none_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"Polling Error: {e}")
        time.sleep(5)
        
