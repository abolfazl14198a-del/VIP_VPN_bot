import telebot
from telebot import types
import json
import os

# ===== تنظیمات =====
TOKEN = "8273042451:AAFWgUH6sdAuL04o3xOrOLEzbBL6ZcmnP4I"
ADMINS = [6125199433, 7977666292]
BOT_LINK = "https://t.me/VIP_VPN_1348_bot"
CHANNEL_LINK = "https://t.me/Abolfzl_1s"
ADMIN_GROUP_USERNAME = "@YourAdminGroupUsername"
USER_FILE = "users.json"
SERVICES_FILE = "services.json"

bot = telebot.TeleBot(TOKEN)

# ===== بارگذاری وضعیت کاربران =====
if os.path.exists(USER_FILE):
    with open(USER_FILE, "r") as f:
        user_joined = json.load(f)
else:
    user_joined = {}

if os.path.exists(SERVICES_FILE):
    with open(SERVICES_FILE, "r") as f:
        user_services = json.load(f)
else:
    user_services = {}

waiting_receipt = {}
support_mode = {}
user_map = {}

admin_group_id = None

# ===== دریافت آیدی گروه ادمین =====
def set_admin_group_id():
    global admin_group_id
    if admin_group_id is None:
        try:
            chat = bot.get_chat(ADMIN_GROUP_USERNAME)
            admin_group_id = chat.id
            print(f"✅ آیدی گروه ادمین شناسایی شد: {admin_group_id}")
        except Exception as e:
            print("❌ مشکل در شناسایی گروه ادمین:", e)

set_admin_group_id()

def save_users():
    with open(USER_FILE, "w") as f:
        json.dump(user_joined, f)

def save_services():
    with open(SERVICES_FILE, "w") as f:
        json.dump(user_services, f)

# ===== منوی اصلی شیشه‌ای =====
def main_menu(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("💳 خرید VPN", callback_data="buy_vpn"),
        types.InlineKeyboardButton("📦 مشاهده پنل‌ها", callback_data="view_panel"),
        types.InlineKeyboardButton("🗂 سرویس‌های من", callback_data="my_services"),
        types.InlineKeyboardButton("🛒 خرید عمده", callback_data="bulk_buy"),
        types.InlineKeyboardButton("👥 معرفی به دوستان", callback_data="refer_friends"),
        types.InlineKeyboardButton("📚 آموزش", callback_data="tutorial"),
        types.InlineKeyboardButton("🛠 پشتیبانی", callback_data="support")
    )
    bot.send_message(chat_id, "لطفاً یکی از گزینه‌ها را انتخاب کنید 👇", reply_markup=markup)

# ===== استارت و عضویت =====
@bot.message_handler(commands=['start'])
def start(message):
    user_id = str(message.from_user.id)
    
    if user_joined.get(user_id) != True:
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("📢 ابتدا عضو کانال شوید", url=CHANNEL_LINK),
            types.InlineKeyboardButton("✅ عضو شدم", callback_data="joined")
        )
        bot.send_message(message.chat.id,
                         f"👋 سلام {message.from_user.first_name} عزیز!\n"
                         "❗ برای استفاده از ربات ابتدا عضو کانال شوید 👇",
                         reply_markup=markup)
    else:
        bot.send_message(message.chat.id,
                         f"🎉 خوش آمدید دوباره {message.from_user.first_name} عزیز!")
        main_menu(message.chat.id)

@bot.callback_query_handler(func=lambda call: call.data == "joined")
def joined_callback(call):
    user_id = str(call.from_user.id)
    user_joined[user_id] = True
    save_users()
    bot.answer_callback_query(call.id, "✅ عضویت تایید شد!")
    bot.send_message(call.message.chat.id,
                     f"🎉 عضویت شما تایید شد {call.from_user.first_name} عزیز!\n"
                     "اکنون می‌توانید از همه امکانات ربات استفاده کنید.")
    main_menu(call.message.chat.id)

# ===== مدیریت دکمه‌ها =====
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = str(call.from_user.id)
    if user_joined.get(user_id) != True and call.data != "joined":
        bot.answer_callback_query(call.id, "❌ لطفاً ابتدا عضو کانال شوید.")
        return

    # دکمه بازگشت عمومی
    def back_to_main():
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(types.InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu"))
        return markup

    # خرید VPN
    if call.data == "buy_vpn":
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("1️⃣ یک ماهه", callback_data="plan_1"),
            types.InlineKeyboardButton("3️⃣ سه ماهه", callback_data="plan_3"),
            types.InlineKeyboardButton("6️⃣ شش ماهه", callback_data="plan_6"),
            types.InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu")
        )
        bot.send_message(call.message.chat.id, "📌 لطفاً پلن مورد نظر خود را انتخاب کنید:", reply_markup=markup)

    elif call.data.startswith("plan_"):
        plan_map = {"plan_1": "VPN یک ماهه", "plan_3": "VPN سه ماهه", "plan_6": "VPN شش ماهه"}
        plan_name = plan_map.get(call.data, "VPN نامعلوم")
        user_services.setdefault(user_id, []).append(plan_name)
        save_services()

        bot.send_message(call.message.chat.id,
                         f"💳 برای پرداخت روی لینک زیر بزنید:\n{BOT_LINK}")
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("✅ پرداخت کردم", callback_data="paid"),
            types.InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu")
        )
        bot.send_message(call.message.chat.id, "بعد از پرداخت روی دکمه زیر بزنید:", reply_markup=markup)

    elif call.data == "paid":
        bot.send_message(call.message.chat.id,
                         "📌 روی «ارسال رسید» بزنید و عکس رسید را ارسال کنید.",
                         reply_markup=back_to_main())
        waiting_receipt[user_id] = True

    elif call.data == "send_receipt":
        bot.send_message(call.message.chat.id, "📌 لطفاً عکس رسید خود را ارسال کنید.", reply_markup=back_to_main())
        waiting_receipt[user_id] = True

    # مشاهده پنل‌ها
    elif call.data == "view_panel":
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("💠 یک ماهه", callback_data="panel_1"),
            types.InlineKeyboardButton("💠 سه ماهه", callback_data="panel_3"),
            types.InlineKeyboardButton("💠 شش ماهه", callback_data="panel_6"),
            types.InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu")
        )
        bot.send_message(call.message.chat.id, "📦 پلن‌ها (فقط مشاهده):", reply_markup=markup)
    elif call.data.startswith("panel_"):
        panel_map = {"panel_1": "یک ماهه: 150 هزار تومان", "panel_3": "سه ماهه: 400 هزار تومان", "panel_6": "شش ماهه: 750 هزار تومان"}
        bot.send_message(call.message.chat.id, f"💠 اطلاعات پلن انتخابی:\n{panel_map.get(call.data)}", reply_markup=back_to_main())

    # سرویس‌های من
    elif call.data == "my_services":
        services = user_services.get(user_id)
        if services and len(services) > 0:
            service_text = "📂 سرویس‌های فعال شما:\n" + "\n".join(f"- {s}" for s in services)
        else:
            service_text = "📂 شما هیچ سرویسی فعال ندارید.\n✅ لطفاً ابتدا یک اشتراک خریداری کنید."
        bot.send_message(call.message.chat.id, service_text, reply_markup=back_to_main())

    # خرید عمده
    elif call.data == "bulk_buy":
        bot.send_message(call.message.chat.id,
                         "🛒 برای خرید عمده لطفاً با پشتیبانی تماس بگیرید.", reply_markup=back_to_main())

    # معرفی به دوستان
    elif call.data == "refer_friends":
        bot.send_message(call.message.chat.id,
                         f"👥 لینک معرفی شما:\n{BOT_LINK}?start={user_id}\n"
                         "با ارسال این لینک به دوستان، هم خودتان و هم دوستانتان جایزه دریافت می‌کنید!",
                         reply_markup=back_to_main())

    # آموزش
    elif call.data == "tutorial":
        bot.send_message(call.message.chat.id,
                         "📌 آموزش وارد کردن اشتراک VPN در V2Ray\n\n"
                         "🌟 مرحله ۱: دانلود برنامه\n"
                         f"✅ برنامه را از کانال دانلود کنید:\n{CHANNEL_LINK}\n"
                         "🌟 مرحله ۲: باز کردن برنامه\n"
                         "✅ برنامه را اجرا کنید و صفحه اصلی نمایش داده می‌شود.\n"
                         "🌟 مرحله ۳: وارد کردن اشتراک\n"
                         "✅ روی دکمه ➕ یا 'Add Subscription' بزنید.\n"
                         "✅ گزینه 'Import from URL' را انتخاب کنید.\n"
                         "✅ لینک اشتراک خود را وارد کنید.\n"
                         "🌟 مرحله ۴: فعال کردن اتصال\n"
                         "✅ روی سرور بزنید تا Connected شود. VPN آماده استفاده است 🎉",
                         reply_markup=back_to_main())

    # پشتیبانی
    elif call.data == "support":
        bot.send_message(call.message.chat.id, "پیام خود را بنویسید تا به پشتیبانی ارسال شود.", reply_markup=back_to_main())
        support_mode[user_id] = True

    elif call.data == "main_menu":
        main_menu(call.message.chat.id)

# ===== مدیریت پیام‌های متنی و عکس =====
@bot.message_handler(content_types=['text', 'photo'])
def handle_message(message):
    user_id = str(message.from_user.id)
    if user_joined.get(user_id) != True:
        bot.send_message(message.chat.id, "❌ لطفاً ابتدا /start را بزنید و عضو شوید.")
        return

    user_name = f"{message.from_user.first_name} {message.from_user.last_name or ''}".strip()

    # پشتیبانی متن
    if message.content_type == "text" and support_mode.get(user_id):
        bot.send_message(message.chat.id, "✅ پیام شما ارسال شد. منتظر پاسخ باشید...")
        if admin_group_id is None:
            set_admin_group_id()
        if admin_group_id:
            msg = bot.send_message(admin_group_id,
                                   f"📩 پیام پشتیبانی\nکاربر: {user_name}\nآیدی: {user_id}\n\n{message.text}")
            user_map[msg.message_id] = user_id
        support_mode[user_id] = False

    # رسید عکس
    elif message.content_type == "photo" and waiting_receipt.get(user_id):
        bot.send_message(message.chat.id, "✅ لطفاً منتظر بمانید، در حال بررسی رسید شما هستیم...")
        if admin_group_id is None:
            set_admin_group_id()
        if admin_group_id:
            msg = bot.send_photo(admin_group_id, message.photo[-1].file_id,
                                 caption=f"📎 رسید جدید\nکاربر: {user_name}\nآیدی: {user_id}")
            user_map[msg.message_id] = user_id
        waiting_receipt[user_id] = False

# ===== پاسخ ادمین از گروه =====
@bot.message_handler(func=lambda m: True)
def admin_reply(message):
    if message.from_user.id in ADMINS and message.reply_to_message:
        reply_id = message.reply_to_message.message_id
        user_id = user_map.get(reply_id)
        if user_id:
            bot.send_message(user_id, f"📩 پاسخ پشتیبانی:\n{message.text}")
            bot.send_message(message.from_user.id, "✅ پیام شما برای کاربر ارسال شد")
        else:
            bot.send_message(message.from_user.id, "❌ کاربر پیدا نشد. لطفاً روی پیام کاربر reply کنید.")

# ===== اجرا =====
print("ربات حرفه‌ای شیشه‌ای با بازگشت به منوی اصلی و گروه ادمین فعال شد 🚀")
bot.polling()
