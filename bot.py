import telebot
import requests
import os
import http.server
import socketserver
import threading
from telebot import types

# Render сервери уйқуга кетмаслиги учун мини-веб-сервер
class HealthCheckHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bot 24/7 faol ishlamoqda!")

    def log_message(self, format, *args):
        return  # Консолни ортиқча логлар билан тўлдирмаслик

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    with socketserver.TCPServer(("", port), HealthCheckHandler) as httpd:
        httpd.serve_forever()

# Веб-серверни алоҳида оқимда (thread) ишга тушириш
threading.Thread(target=run_web_server, daemon=True).start()

# Сизнинг бот токенингиз
TOKEN = '8826819885:AAFuOjgp0bXVb2bUa4owfnSIaxKUNee87jU'
bot = telebot.TeleBot(TOKEN)

# Фойдаланувчиларни сақлаш учун файл
DB_FILE = "users_namoz.txt"

def save_user(user_id):
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            f.write(str(user_id) + "\n")
    else:
        with open(DB_FILE, "r") as f:
            users = f.read().splitlines()
        if str(user_id) not in users:
            with open(DB_FILE, "a") as f:
                f.write(str(user_id) + "\n")

# Асосий вилоятлар рўйхати
REGIONS = {
    "Tashkent": "Тошкент",
    "Andijan": "Андижон",
    "Namangan": "Наманган",
    "Fergana": "Фарғона",
    "Bukhara": "Бухоро",
    "Khiva": "Хива",
    "Karshi": "Қарши",
    "Termez": "Термиз",
    "Jizzakh": "Жиззах",
    "Gulistan": "Гулистон",
    "Navoiy": "Навоий",
    "Nukus": "Нукус"
}

# Самарқанд вилояти ичидаги 10 та ҳудуд ва Мойбулоқ қишлоғининг GPS координаталари
SAMARKAND_PLACES = {
    "Самарқанд шаҳри": {"lat": 39.6542, "lng": 66.9597},
    "Мойбулоқ": {"lat": 39.8492, "lng": 67.3512}, 
    "Каттақўрғон": {"lat": 39.8978, "lng": 66.2625},
    "Ургут": {"lat": 39.4053, "lng": 67.2475},
    "Булунғур": {"lat": 39.7608, "lng": 67.2758},
    "Жомбой": {"lat": 39.6975, "lng": 67.0894},
    "Иштихон": {"lat": 40.1175, "lng": 66.4856},
    "Пастдарғом": {"lat": 39.7003, "lng": 66.7847},
    "Оқдарё": {"lat": 39.7686, "lng": 66.8622},
    "Пайариқ": {"lat": 39.9936, "lng": 66.8525}
}

def get_main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    buttons = [types.KeyboardButton(text=name) for name in REGIONS.values()]
    buttons.insert(1, types.KeyboardButton(text="Самарқанд"))
    keyboard.add(*buttons)
    return keyboard

def get_samarkand_keyboard():
    keyboard = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    buttons = [types.KeyboardButton(text=name) for name in SAMARKAND_PLACES.keys()]
    keyboard.add(*buttons)
    keyboard.add(types.KeyboardButton(text="⬅️ Орқага"))
    return keyboard

@bot.message_handler(commands=['start'])
def send_welcome(message):
    save_user(message.from_user.id)
    welcome_text = (
        "🕋 Ассалому алайкум! \"МОЙБУЛОҚ намоз вақтлари\" ботига хуш келибсиз.\n\n"
        "Намоз вақтларини билиш учун қуйидаги менюдан вилоятингизни танланг: 👇"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=get_main_keyboard())

@bot.message_handler(commands=['stat'])
def show_stat(message):
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            count = len(f.read().splitlines())
        bot.reply_to(message, f"📊 Ботингиз аъзолари сони: {count} та")
    else:
        bot.reply_to(message, "📊 Ҳозирча аъзолар йўқ.")

@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    user_choice = message.text

    if user_choice == "Самарқанд":
        bot.send_message(
            message.chat.id, 
            "📍 Самарқанд вилояти бўйича ҳудудни танланг: 👇", 
            reply_markup=get_samarkand_keyboard()
        )
        return

    elif user_choice == "⬅️ Орқага":
        bot.send_message(
            message.chat.id, 
            "Асосий менюга қайтдингиз. Вилоятингизни танланг: 👇", 
            reply_markup=get_main_keyboard()
        )
        return

    elif user_choice in SAMARKAND_PLACES:
        place_data = SAMARKAND_PLACES[user_choice]
        try:
            url = f"https://api.aladhan.com/v1/timings?latitude={place_data['lat']}&longitude={place_data['lng']}&method=3"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            timings = data['data']['timings']
            date_gregorian = data['data']['date']['gregorian']['date']
            day_name = data['data']['date']['gregorian']['weekday']['en']
            
            weekdays = {
                "Monday": "Душанба", "Tuesday": "Сешанба", "Wednesday": "Чоршанба",
                "Thursday": "Пайшанба", "Friday": "Жума", "Saturday": "Шанба", "Sunday": "Якшанба"
            }
            uz_day = weekdays.get(day_name, day_name)
            
            text = (
                f"🕌 *{user_choice}* учун намоз вақтлари\n"
                f"📆 Бугун: {date_gregorian} ({uz_day})\n\n"
                f"🌅 Тонг (Саҳарлик): *{timings['Fajr']}*\n"
                f"🌞 Қуёш: *{timings['Sunrise']}*\n"
                f" Peshin: *{timings['Dhuhr']}*\n"
                f" Asr: *{timings['Asr']}*\n"
                f" Shom (Ифтор): *{timings['Maghrib']}*\n"
                f" Xufton: *{timings['Isha']}*\n\n"
                f"⚠️ *Манба:* Aladhan Global Prayer Times."
            )
            bot.send_message(message.chat.id, text, parse_mode="Markdown")
            
        except Exception as e:
            bot.send_message(message.chat.id, f"❌ Намоз вақтларини ҳисоблашда хатолик бўлди: {e}")
        return

    else:
        city_en = None
        for en_name, uz_name in REGIONS.items():
            if uz_name == user_choice:
                city_en = en_name
                break
                
        if city_en:
            try:
                url = f"https://api.aladhan.com/v1/timingsByCity?city={city_en}&country=Uzbekistan&method=3"
                response = requests.get(url, timeout=10)
                data = response.json()
                
                timings = data['data']['timings']
                date_gregorian = data['data']['date']['gregorian']['date']
                day_name = data['data']['date']['gregorian']['weekday']['en']
                
                weekdays = {
                    "Monday": "Душанба", "Tuesday": "Сешанба", "Wednesday": "Чоршанба",
                    "Thursday": "Пайшанба", "Friday": "Жума", "Saturday": "Шанба", "Sunday": "Якшанба"
                }
                uz_day = weekdays.get(day_name, day_name)
                
                text = (
                    f"🕌 *{user_choice} шаҳри* учун намоз вақтлари\n"
                    f"📆 Бугун: {date_gregorian} ({uz_day})\n\n"
                    f"🌅 Тонг (Саҳарлик): *{timings['Fajr']}*\n"
                    f"🌞 Қуёш: *{timings['Sunrise']}*\n"
                    f" Peshin: *{timings['Dhuhr']}*\n"
                    f" Asr: *{timings['Asr']}*\n"
                    f" Shom (Ифтор): *{timings['Maghrib']}*\n"
                    f" Xufton: *{timings['Isha']}*\n\n"
                    f"⚠️ *Манба:* Aladhan Global Prayer Times."
                )
                bot.send_message(message.chat.id, text, parse_mode="Markdown")
                
            except Exception as e:
                bot.send_message(message.chat.id, f"❌ Намоз вақтларини олишда хатолик: {e}")
        else:
            bot.send_message(message.chat.id, "Илтимос, менюдаги тугмалардан фойдаланинг! 👇", reply_markup=get_main_keyboard())

print("Намоз боти ва мини-веб-сервер муваффақиятли ишга тушди...")
bot.infinity_polling()
