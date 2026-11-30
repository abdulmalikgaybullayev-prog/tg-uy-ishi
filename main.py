import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

import os, threading, time

from flask import Flask


TOKEN = os.environ.get("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

savollar = [
    ("O'zbekiston poytaxti?", "Toshkent", ["Samarqand", "Toshkent", "Buxoro", "Xiva"]),
    ("2 + 2 * 2 = ?", "6", ["4", "6", "8", "10"]),
]

holat = {}


def savolni_yubor(chat_id, index):
    savol, _, variantlar = savollar[index]
    keyboard = InlineKeyboardMarkup()
    keyboard.row(
        InlineKeyboardButton(variantlar[0], callback_data=f"answer:{index}:0"),
        InlineKeyboardButton(variantlar[1], callback_data=f"answer:{index}:1"),
    )
    keyboard.row(
        InlineKeyboardButton(variantlar[2], callback_data=f"answer:{index}:2"),
        InlineKeyboardButton(variantlar[3], callback_data=f"answer:{index}:3"),
    )
    bot.send_message(chat_id, savol, reply_markup=keyboard)


@bot.message_handler(commands=["start"])
def start(m):
    holat[m.chat.id] = [0, 0]
    savolni_yubor(m.chat.id, 0)


@bot.callback_query_handler(func=lambda call: call.data.startswith("answer:"))
def javob(call):
    chat_id = call.message.chat.id
    if chat_id not in holat:
        bot.answer_callback_query(call.id, "Avval /start buyrug'ini bosing")
        return

    _, savol_index, answer_index = call.data.split(":")
    savol_index = int(savol_index)
    answer_index = int(answer_index)
    i, ball = holat[chat_id]

    if savol_index != i:
        bot.answer_callback_query(call.id, "Bu savol allaqachon yopilgan")
        return

    savol, togri_javob, variantlar = savollar[i]
    tanlangan = variantlar[answer_index]

    if tanlangan.lower() == togri_javob.lower():
        ball += 1
        bot.answer_callback_query(call.id, "To'g'ri!", show_alert=False)
    else:
        bot.answer_callback_query(call.id, "Noto'g'ri!", show_alert=False)

    i += 1
    if i < len(savollar):
        holat[chat_id] = [i, ball]
        savolni_yubor(chat_id, i)
    else:
        bot.send_message(chat_id, f"Tugadi! Natija: {ball}/{len(savollar)}")
        del holat[chat_id]


@bot.message_handler(func=lambda m: True)
def matn(m):
    if m.chat.id not in holat:
        bot.send_message(m.chat.id, "Boshlash uchun /start bosing")

app = Flask(__name__)

@app.route('/')
def health():
    return "BOT ISHLAYAPTI", 200

def run_bot():
    bot.remuve_webhook()
    while True:
        try:
            bot.infinity_polling(timeout=30, long_polling_timeout=30)
        except Exception as e:
            print("Polling xatosi:", e, flush=True)
        time.sleep(5)


if __name__ == "__main__":
    threading.Thread(target=run_bot, deamon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
            

bot.infinity_polling()
