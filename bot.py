import telebot
from telebot import types
import os
import time

# Сизнинг ҳақиқий намоз ботингиз калити (TOKEN)
TOKEN = '8826819885:AAFuOjgp0bXVb2bUa4owfnSIaxKUNee87jU'
bot = telebot.TeleBot(TOKEN)

def get_offline_times(shahar):
    lt = time.localtime()
    kun = lt.tm_mday
    oy = lt.tm_mon
    
    sana_matni = f"{kun}-июль" if oy == 7 else f"{kun}-август" if oy == 8 else f"{kun}-сентябрь"
    hafta_kunlari = ["Душанба", "Сешанба", "Чоршанба", "Пайшанба", "Жума", "Шакар", "Якшанба"]
    hafta_kuni = hafta_kunlari[lt.tm_wday]

    if oy == 7:
        return {
            "sana": sana_matni, "kun": hafta_kuni,
            "tong": "03:48", "quyosh": "05:23", "peshin": "12:44", "asr": "17:37", "shom": "19:59", "hufton": "21:30"
        }
    elif oy == 8:
        if kun <= 10:
            return {
                "sana": sana_matni, "kun": hafta_kuni,
                "tong": "03:55", "quyosh": "05:29", "peshin": "12:44", "asr": "17:32", "shom": "19:49", "hufton": "21:18"
            }
        elif kun <= 20:
            return {
                "sana": sana_matni, "kun": hafta_kuni,
                "tong": "04:05", "quyosh": "05:37", "peshin": "12:42", "asr": "17:25", "shom": "19:36", "hufton": "21:04"
            }
        else:
            return {
                "sana": sana_matni, "kun": hafta_kuni,
                "tong": "04:15", "quyosh": "05:46", "peshin": "12:40", "asr": "17:16", "shom": "19:20", "hufton": "20:48"
            }
    else:
        return {
            "sana": sana_matni, "kun": hafta_kuni,
            "tong": "04:28", "quyosh": "05:58", "peshin": "12:34", "asr": "17:03", "shom": "18:59", "hufton": "20:26"
        }

@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "🇺🇿 Мойбулоқ намоз вақтлари ботига хуш келибсиз! 🕌\n\n"
        "Намоз вақтларини билиш учун туман номини ёзиб юборинг.\n"
        "Масалан: **Мойбулоқ** ёки **Каттақўрғон**"
    )
    try:
        bot.reply_to(message, welcome_text)
    except:
        pass

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    text = message.text.strip().lower()
    
    if "мойбулоқ" in text or "moybuloq" in text:
        nomi = "Мойбулоқ"
    elif "каттақўрғон" in text or "kattaqorgon" in text:
        nomi = "Каттақўрғон"
    else:
        try:
            bot.reply_to(message, "🧐 Илтимос, туман номини тўғри ёзинг (Масалан: Мойбулоқ ёки Каттақўрғон)")
        except:
            pass
        return

    times = get_offline_times(nomi)
    
    javob = (
        f"🕌 **{nomi}** учун Намоз вақтлари ({times['sana']}):\n"
        f"📆 Кун: {times['kun']}\n\n"
        f"🌅 Тонг (Саҳарлик): **{times['tong']}**\n"
        f"☀️ Қуёш: **{times['quyosh']}**\n"
        f" Peshin: **{times['peshin']}**\n"
        f" Asr: **{times['asr']}**\n"
        f" Shom (Ифторлик): **{times['shom']}**\n"
        f" Hufton: **{times['hufton']}**\n\n"
        f"© Манба: Islom.uz"
    )
    try:
        bot.reply_to(message, javob, parse_mode="Markdown")
    except:
        pass

bot.infinity_polling()
