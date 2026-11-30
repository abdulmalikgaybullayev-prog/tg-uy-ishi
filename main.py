import os
import threading
import time

from dotenv import load_dotenv
from flask import Flask
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

load_dotenv()

TOKEN = os.environ.get("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN muhit o‘zgaruvchisi topilmadi")

bot = telebot.TeleBot(TOKEN)

savollar = [
    ("O'zbekiston poytaxti?", "Toshkent", ["Samarqand", "Toshkent", "Buxoro", "Xiva"]),
    ("2 + 2 * 2 = ?", "6", ["4", "6", "8", "10"]),
    (
        "Insonning eng katta organi nima?",
        "Terisi",
        ["Yurak", "Jigar", "Terisi", "Miya"],
    ),
    (
        "Yer Quyosh atrofida necha kunda aylanadi?",
        "365 kun",
        ["24 soat", "30 kun", "365 kun", "100 kun"],
    ),
    ("O'zbek alifbosida nechta harf bor?", "29", ["28", "29", "30", "32"]),
    (
        "Qaysi sayyora 'Qizil sayyora' deb ataladi?",
        "Mars",
        ["Merkuriy", "Mars", "Venera", "Saturn"],
    ),
    (
        "O'zbekiston bayrog'ida nechta yulduz tasvirlangan?",
        "12",
        ["8", "10", "12", "16"],
    ),
    (
        "Vatan himoyachilari kuni qachon nishonlanadi?",
        "14 yanvar",
        ["8 mart", "1 sentabr", "14 yanvar", "31 dekabr"],
    ),
]

holat = {}


def savolni_yubor(chat_id, index):
    savol, _, variantlar = savollar[index]
    keyboard = InlineKeyboardMarkup(row_width=2)

    for answer_index in range(0, len(variantlar), 2):
        keyboard.row(
            InlineKeyboardButton(
                variantlar[answer_index],
                callback_data=f"answer:{index}:{answer_index}",
            ),
            InlineKeyboardButton(
                variantlar[answer_index + 1],
                callback_data=f"answer:{index}:{answer_index + 1}",
            ),
        )

    bot.send_message(chat_id, savol, reply_markup=keyboard)


@bot.message_handler(commands=["start"])
def start(message):
    holat[message.chat.id] = [0, 0]
    savolni_yubor(message.chat.id, 0)


@bot.callback_query_handler(func=lambda call: call.data.startswith("answer:"))
def javob(call):
    chat_id = call.message.chat.id

    if chat_id not in holat:
        bot.answer_callback_query(call.id, "Avval /start buyrug'ini bosing")
        return

    try:
        _, savol_index, answer_index = call.data.split(":")
        savol_index = int(savol_index)
        answer_index = int(answer_index)
    except (TypeError, ValueError):
        bot.answer_callback_query(call.id, "Xato javob")
        return

    i, ball = holat[chat_id]

    if savol_index != i:
        bot.answer_callback_query(call.id, "Bu savol allaqachon yopilgan")
        return

    _, togri_javob, variantlar = savollar[i]

    if 0 <= answer_index < len(variantlar):
        tanlangan = variantlar[answer_index]
    else:
        bot.answer_callback_query(call.id, "Xato variant")
        return

    if tanlangan.lower() == togri_javob.lower():
        ball += 1
        bot.answer_callback_query(call.id, "To'g'ri!")
    else:
        bot.answer_callback_query(call.id, f"Noto'g'ri! To'g'ri javob: {togri_javob}")

    i += 1

    if i < len(savollar):
        holat[chat_id] = [i, ball]
        savolni_yubor(chat_id, i)
    else:
        bot.send_message(chat_id, f"Test tugadi! Natija: {ball}/{len(savollar)}")
        del holat[chat_id]


@bot.message_handler(func=lambda message: True)
def matn(message):
    if message.chat.id not in holat:
        bot.send_message(message.chat.id, "Testni boshlash uchun /start yuboring")


app = Flask(__name__)


@app.route("/")
def health():
    return "BOT ISHLAYAPTI", 200


@app.route("/health")
def health_check():
    return "OK", 200


def run_bot():
    try:
        bot.remove_webhook()
    except Exception as error:
        print(f"Webhookni o'chirishda xato: {error}", flush=True)

    while True:
        try:
            bot.infinity_polling(
                timeout=30,
                long_polling_timeout=30,
                allowed_updates=["message", "callback_query"],
            )
        except Exception as error:
            print(f"Polling xatosi: {error}", flush=True)
            time.sleep(5)


if __name__ == "__main__":
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()

    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port, debug=False)
