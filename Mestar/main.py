import json
import time
import os
from twilio.rest import Client

# --- إعدادات اللعبة ---
PLAYERS_FILE = "data/players.json"
QUESTIONS_FILE = "data/questions.json"
WHATSAPP_SUBSCRIPTION = "01044101582"
WHATSAPP_REWARD = "01030154528"
SUBSCRIPTION_PRICE = 35
MAX_ERRORS = 3
TIME_PER_QUESTION = 15

# --- ألوان Termux ---
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

# --- Twilio إعداد ---
TWILIO_SID = "ضع هنا ACCOUNT_SID"
TWILIO_AUTH = "ضع هنا AUTH_TOKEN"
TWILIO_NUMBER = "whatsapp:+14155238886"
client = Client(TWILIO_SID, TWILIO_AUTH)

def send_whatsapp(to_number, message):
    client.messages.create(
        body=message,
        from_=TWILIO_NUMBER,
        to=f"whatsapp:+{to_number}"
    )

# --- رسم شعار ASCII ---
def logo():
    print(Colors.OKCYAN + r"""
 __  __          _____ _______ _______ ______ 
|  \/  |   /\   |  __ \__   __|__   __|  ____|
| \  / |  /  \  | |  | | | |     | |  | |__   
| |\/| | / /\ \ | |  | | | |     | |  |  __|  
| |  | |/ ____ \| |__| | | |     | |  | |____ 
|_|  |_/_/    \_\_____/  |_|     |_|  |______|
    """ + Colors.ENDC)

# --- تحميل البيانات ---
if os.path.exists(PLAYERS_FILE):
    with open(PLAYERS_FILE, "r") as f:
        players = json.load(f)
else:
    players = {}

with open(QUESTIONS_FILE, "r") as f:
    questions = json.load(f)

def save_players():
    with open(PLAYERS_FILE, "w") as f:
        json.dump(players, f, indent=4)

# --- تسجيل حساب ---
def register():
    logo()
    print(Colors.HEADER + "مرحبا بك في Mestar!" + Colors.ENDC)
    username = input("ادخل اسم المستخدم: ")
    phone = input("ادخل رقم الهاتف: ")
    if phone in players:
        print(Colors.FAIL + "هذا الرقم مسجل مسبقًا." + Colors.ENDC)
        return
    players[phone] = {"username": username, "paid": False, "active": False, "errors": 0, "score": 0}
    save_players()
    print(Colors.OKGREEN + f"تم التسجيل بنجاح. الآن ادفع الاشتراك {SUBSCRIPTION_PRICE} ج. رقم الكاش: {WHATSAPP_SUBSCRIPTION}" + Colors.ENDC)
    payment(phone)

# --- الدفع ---
def payment(phone):
    print("\n--- ادخل بيانات التحويل ---")
    sender_number = input("ادخل رقم الحساب الذي حولت منه: ")
    print(f"تم تسجيل بيانات التحويل تلقائيًا.")
    message = f"اللاعب {players[phone]['username']} دفع {SUBSCRIPTION_PRICE} ج. رقم الحساب: {sender_number}"
    send_whatsapp(WHATSAPP_SUBSCRIPTION, message)
    input("اضغط Enter بعد تحويل المبلغ...")
    print("بانتظار تفعيل الإدارة...")

# --- تفعيل الحساب ---
def activate_account():
    admin_pass = input("ادخل الرقم السري للإدارة: ")
    if admin_pass != "01554088478":
        print("رقم غير صحيح")
        return
    phone_to_activate = input("ادخل رقم اللاعب لتفعيله: ")
    if phone_to_activate in players:
        players[phone_to_activate]["active"] = True
        players[phone_to_activate]["paid"] = True
        save_players()
        print("تم تفعيل حساب اللاعب.")
    else:
        print("رقم اللاعب غير موجود.")

# --- المسابقة ---
def start_quiz(phone):
    player = players[phone]
    if not player["active"]:
        print(Colors.WARNING + "حسابك غير مفعل بعد." + Colors.ENDC)
        return
    print(Colors.OKBLUE + f"\n--- بداية المسابقة لـ {player['username']} ---" + Colors.ENDC)
    for idx, q in enumerate(questions):
        print(Colors.HEADER + f"\nالسؤال {idx+1}: {q['question']}" + Colors.ENDC)
        for i,opt in enumerate(q['options']):
            print(f"{i+1}. {opt}")
        start_time = time.time()
        answer = input("اختر الإجابة (رقم): ")
        elapsed = time.time() - start_time
        if elapsed > TIME_PER_QUESTION:
            print(Colors.FAIL + "انتهى الوقت!" + Colors.ENDC)
            player["errors"] += 1
        elif q['options'][int(answer)-1] != q['answer']:
            print(Colors.FAIL + "خطأ!" + Colors.ENDC)
            player["errors"] += 1
        else:
            print(Colors.OKGREEN + "صحيح!" + Colors.ENDC)
            player["score"] += 1
        if player["errors"] >= MAX_ERRORS:
            print(Colors.FAIL + "تم حذف الحساب بسبب الأخطاء الثلاثة." + Colors.ENDC)
            del players[phone]
            save_players()
            return
        save_players()
    print(Colors.OKCYAN + f"\nانتهت المسابقة! مجموع نقاطك: {player['score']}" + Colors.ENDC)
    message = f"اللاعب {player['username']} انتهى من المسابقة وحصل على الجائزة."
    send_whatsapp(WHATSAPP_REWARD, message)
    print(Colors.OKGREEN + f"تم إرسال رسالة استلام الجائزة تلقائيًا للواتس: {WHATSAPP_REWARD}" + Colors.ENDC)

# --- لوحة اللاعبين ---
def leaderboard():
    sorted_players = sorted([p for p in players.values() if p.get("score")], key=lambda x: -x["score"])
    top_50 = sorted_players[:50]
    print(Colors.OKBLUE + "\n--- أفضل 50 لاعب ---" + Colors.ENDC)
    for idx,p in enumerate(top_50):
        print(Colors.OKGREEN + f"{idx+1}. {p['username']} - نقاط: {p['score']}" + Colors.ENDC)

# --- القائمة الرئيسية ---
def main():
    while True:
        print("\nMestar Menu:\n1. تسجيل حساب\n2. تفعيل حساب (إدارة)\n3. بدء المسابقة\n4. لوحة اللاعبين\n5. خروج")
        choice = input("اختر رقم: ")
        if choice == "1":
            register()
        elif choice == "2":
            activate_account()
        elif choice == "3":
            phone = input("ادخل رقم هاتفك: ")
            if phone in players:
                start_quiz(phone)
            else:
                print("رقم غير مسجل.")
        elif choice == "4":
            leaderboard()
        elif choice == "5":
            break
        else:
            print("اختيار غير صحيح.")

if __name__ == "__main__":
    main()
