import telebot
from telebot import types

TOKEN = "8584036891:AAF6HcF6_x_MTpI3eHXmrTHbEyx_2jB4bzI"
ADMIN_ID = 1459851626
KANAL = "https://t.me/+_nW0qSi5q901MDVi"
KARTA = "4073420074316427"

bot = telebot.TeleBot(TOKEN)

pending = {}

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("💎 VIP • KANALGA ulanish"))
    markup.add(types.KeyboardButton("📅 Mening obunam"))
    markup.add(types.KeyboardButton("📖 Qo'llanma"))
    bot.send_message(message.chat.id, 
        "👋 Assalomu alaykum!\n\nBu bot orqali VIP kanallarimizga obuna bo'lishingiz mumkin.\n\nQuyidagi tugmalar orqali tariflarni ko'ring yoki qo'llanmani o'qing.",
        reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "💎 VIP • KANALGA ulanish")
def vip(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("10 kunlik - 20,000 so'm", callback_data="tarif_10"))
    markup.add(types.InlineKeyboardButton("20 kunlik - 35,000 so'm", callback_data="tarif_20"))
    markup.add(types.InlineKeyboardButton("30 kunlik - 50,000 so'm", callback_data="tarif_30"))
    bot.send_message(message.chat.id, "💎 Tarifni tanlang:", reply_markup=markup)

@bot.callback_query_handler(func=lambda c: c.data.startswith("tarif_"))
def tarif(call):
    tariflar = {
        "tarif_10": ("10 kunlik", "20,000"),
        "tarif_20": ("20 kunlik", "35,000"),
        "tarif_30": ("30 kunlik", "50,000"),
    }
    nom, narx = tariflar[call.data]
    pending[call.from_user.id] = {"tarif": nom, "narx": narx}
    bot.send_message(call.message.chat.id,
        f"✅ Siz {nom} ({narx} so'm) tarifini tanladingiz!\n\n"
        f"💳 Karta raqamiga to'lov qiling:\n"
        f"`{KARTA}`\n\n"
        f"To'lovdan so'ng CHEK RASMINI yuboring!",
        parse_mode="Markdown")

@bot.message_handler(content_types=['photo'])
def chek(message):
    if message.from_user.id in pending:
        tarif_info = pending[message.from_user.id]
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"ok_{message.from_user.id}"),
            types.InlineKeyboardButton("❌ Rad etish", callback_data=f"rad_{message.from_user.id}")
        )
        bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)
        bot.send_message(ADMIN_ID,
            f"👤 Foydalanuvchi: @{message.from_user.username}\n"
            f"🆔 ID: {message.from_user.id}\n"
            f"📦 Tarif: {tarif_info['tarif']} - {tarif_info['narx']} so'm",
            reply_markup=markup)
        bot.send_message(message.chat.id, "✅ Chekingiz adminga yuborildi! Tasdiqlashni kuting...")

@bot.callback_query_handler(func=lambda c: c.data.startswith("ok_") or c.data.startswith("rad_"))
def admin_qaror(call):
    user_id = int(call.data.split("_")[1])
    if call.data.startswith("ok_"):
        bot.send_message(user_id,
            f"🎉 To'lovingiz tasdiqlandi!\n\nVIP kanalga qo'shiling:\n{KANAL}")
        bot.send_message(ADMIN_ID, "✅ Foydalanuvchiga link yuborildi!")
        pending.pop(user_id, None)
    else:
        bot.send_message(user_id, "❌ To'lovingiz tasdiqlanmadi. Qayta urinib ko'ring.")
        bot.send_message(ADMIN_ID, "❌ Rad etildi!")

@bot.message_handler(func=lambda m: m.text == "📅 Mening obunam")
def obunam(message):
    bot.send_message(message.chat.id, "📅 Hozircha faol obunangiz yo'q.")

@bot.message_handler(func=lambda m: m.text == "📖 Qo'llanma")
def qollanma(message):
    bot.send_message(message.chat.id,
        "📖 Qo'llanma:\n\n"
        "1. Tarifni tanlang\n"
        "2. Karta raqamiga to'lov qiling\n"
        "3. Chek rasmini yuboring\n"
        "4. Admin tasdiqlaydi\n"
        "5. VIP kanalga qo'shilasiz! 🎉")

bot.polling()
