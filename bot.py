import telebot
import requests
import json
import os
import time
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

# ============ CONFIG ============
BOT_TOKEN = "9230203843:AAGUWjQCN4RZJF-5yakLiD0-OADB6dKknLo"
ADMIN_ID = 8489714123
HIKER_KEY = "c96xx8shnt22nhgmz5yd5fc42ybf0sqa"
HIKER_API = "https://api.hikerapi.com/v2"
HELP_USERNAME = "@CHETANX_010"
DB_FILE = "ig_users.json"

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")


# ============ DATABASE ============
def load_db():
    if not os.path.exists(DB_FILE):
        return {"used": {}}
    with open(DB_FILE, "r") as f:
        return json.load(f)


def save_db(d):
    with open(DB_FILE, "w") as f:
        json.dump(d, f, indent=2)


db = load_db()


# ============ FETCH ============
def fetch_profile(username):
    url = f"{HIKER_API}/user/by/username"
    headers = {"accept": "application/json", "x-access-key": HIKER_KEY}
    params = {"username": username.lower().replace("@", "").strip()}
    try:
        r = requests.get(url, headers=headers, params=params, timeout=30)
        if r.status_code != 200:
            return {"error": f"HTTP {r.status_code}"}
        data = r.json()
        if "error" in data:
            return {"error": data["error"]}
        if "user" not in data:
            return {"error": "User not found"}
        return data["user"]
    except Exception as e:
        return {"error": str(e)}


# ============ FORMAT ============
def format_profile(user):
    if "error" in user:
        return f"❌ <b>Error:</b> {user['error']}", ""

    name = user.get("full_name") or "—"
    username = user.get("username") or "—"
    uid = user.get("pk") or "—"
    bio = user.get("biography") or "—"
    followers = user.get("follower_count", 0)
    following = user.get("following_count", 0)
    posts = user.get("media_count", 0)
    reels = user.get("total_clips_count", 0)
    is_private = user.get("is_private", False)
    is_verified = user.get("is_verified", False)
    is_business = user.get("is_business", False)
    account_type = user.get("account_type", 0)
    external_url = user.get("external_url") or "—"
    fb_id = user.get("fbid_v2") or "—"
    interop_fb = user.get("interop_messaging_user_fbid") or "—"
    profile_pic = user.get("profile_pic_url") or ""
    hd_pic = user.get("hd_profile_pic_url_info", {}).get("url", profile_pic)

    # Contact info
    public_email = user.get("public_email") or "—"
    public_phone = user.get("public_phone_number") or "—"
    phone_country = user.get("public_phone_country_code") or ""
    if public_phone != "—" and phone_country:
        public_phone = phone_country + " " + public_phone
    city = user.get("city_name") or "—"
    zip_code = user.get("zip") or "—"
    address = user.get("address_street") or "—"
    business_contact = user.get("business_contact_method") or "—"
    category = user.get("category") or "—"

    # Threads
    threads = f"https://www.threads.net/@{username}"
    insta = f"https://www.instagram.com/{username}/"

    type_map = {0: "Personal", 1: "Personal", 2: "Business", 3: "Creator"}
    acc_type = type_map.get(account_type, "Unknown")

    private_str = "🔒 Private" if is_private else "🌍 Public"
    verified_str = "✅ Yes" if is_verified else "❌ No"
    business_str = "💼 Yes" if is_business else "❌ No"

    text = (
        "╔══════════════════════════════╗\n"
        "║   📸 <b>INSTAGRAM PROFILE</b>     ║\n"
        "╚══════════════════════════════╝\n\n"
        "┌── 👤 <b>IDENTITY</b> ──\n"
        f"│ 📛 Name     : <b>{name}</b>\n"
        f"│ 🔗 Username : @{username}\n"
        f"│ 🆔 User ID  : <code>{uid}</code>\n"
        f"│ 📱 Type     : {acc_type}\n"
        "└──────────────────────\n\n"
        "┌── 📝 <b>BIO</b> ──\n"
    )
    for line in bio.split("\n"):
        text += f"│ {line}\n"
    text += (
        "└──────────────────────\n\n"
        "┌── 📊 <b>STATS</b> ──\n"
        f"│ 👥 Followers : <b>{followers:,}</b>\n"
        f"│ 👤 Following : <b>{following:,}</b>\n"
        f"│ 📸 Posts     : <b>{posts}</b>\n"
        f"│ 🎬 Reels     : <b>{reels}</b>\n"
        "└──────────────────────\n\n"
        "┌── 🔍 <b>STATUS</b> ──\n"
        f"│ 🔓 Privacy   : {private_str}\n"
        f"│ ✅ Verified  : {verified_str}\n"
        f"│ 💼 Business  : {business_str}\n"
        f"│ 📂 Category  : {category}\n"
        "└──────────────────────\n\n"
        "┌── 📞 <b>CONTACT INFO</b> ──\n"
        f"│ 📧 Email     : {public_email}\n"
        f"│ 📱 Phone     : {public_phone}\n"
        f"│ 🏙️ City      : {city}\n"
        f"│ 📮 Zip       : {zip_code}\n"
        f"│ 🏠 Address   : {address}\n"
        f"│ 💬 Contact   : {business_contact}\n"
        f"│ 🌐 Website   : {external_url}\n"
        "└──────────────────────\n\n"
        "┌── 🔗 <b>LINKS</b> ──\n"
        f"│ 📷 Instagram : <a href='{insta}'>Open</a>\n"
        f"│ 🧵 Threads   : <a href='{threads}'>Open</a>\n"
        f"│ 📘 FB ID     : <code>{fb_id}</code>\n"
        f"│ 💬 FB Interop: <code>{interop_fb}</code>\n"
        "└──────────────────────\n"
    )
    return text, hd_pic


# ============ KEYBOARDS ============
def main_keyboard(user_id):
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(KeyboardButton("🔍 Search Profile"))
    kb.add(KeyboardButton("👤 My Status"), KeyboardButton("❓ Help"))
    if user_id == ADMIN_ID:
        kb.add(KeyboardButton("👑 Admin Panel"))
    return kb


def admin_keyboard():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("📊 Stats", callback_data="adm_stats"),
        InlineKeyboardButton("🔄 Reset User", callback_data="adm_reset")
    )
    kb.add(InlineKeyboardButton("📢 Broadcast", callback_data="adm_broadcast"))
    return kb


# ============ START ============
@bot.message_handler(commands=["start"])
def start(msg):
    user_id = str(msg.from_user.id)
    name = msg.from_user.first_name or "User"

    if user_id not in db["used"]:
        db["used"][user_id] = False
        save_db(db)

    welcome = (
        "╔══════════════════════════════╗\n"
        "║   🌟 <b>INSTA OSINT BOT</b>      ║\n"
        "║        <b>PREMIUM</b>              ║\n"
        "╚══════════════════════════════╝\n\n"
        f"👋 Welcome, <b>{name}</b>!\n\n"
        "🎯 <b>Features:</b>\n"
        "• Full Instagram Profile Lookup\n"
        "• Bio • Stats • Contact Info\n"
        "• HD Profile Picture\n"
        "• Direct Links\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "📌 Normal users: <b>1 search</b>\n"
        "📌 Admin: <b>Unlimited</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👑 Owner: {HELP_USERNAME}"
    )
    bot.send_message(msg.chat.id, welcome, reply_markup=main_keyboard(msg.from_user.id))


# ============ SEARCH ============
@bot.message_handler(func=lambda m: m.text == "🔍 Search Profile")
def ask_username(msg):
    user_id = str(msg.from_user.id)

    if user_id != str(ADMIN_ID) and db["used"].get(user_id, False):
        bot.send_message(
            msg.chat.id,
            "⚠️ <b>Limit Reached</b>\n\n"
            "Tumne apni 1 free search use kar li hai.\n\n"
            f"Contact owner: {HELP_USERNAME}",
            reply_markup=main_keyboard(msg.from_user.id)
        )
        return

    sent = bot.send_message(
        msg.chat.id,
        "📝 <b>Send Instagram Username</b>\n\n"
        "Example: <code>myra.singh_demo</code>"
    )
    bot.register_next_step_handler(sent, do_search)


def do_search(msg):
    user_id = str(msg.from_user.id)
    username = (msg.text or "").strip().replace("@", "")

    if not username:
        bot.send_message(msg.chat.id, "❌ Invalid username")
        return

    if user_id != str(ADMIN_ID) and db["used"].get(user_id, False):
        bot.send_message(msg.chat.id, "⚠️ Limit already used.", reply_markup=main_keyboard(msg.from_user.id))
        return

    wait = bot.send_message(msg.chat.id, "⏳ <b>Fetching profile...</b>")

    user = fetch_profile(username)

    if "error" in user:
        bot.edit_message_text(
            f"❌ <b>Failed</b>\n\n{user['error']}",
            msg.chat.id,
            wait.message_id
        )
        return

    text, hd_pic = format_profile(user)

    if user_id != str(ADMIN_ID):
        db["used"][user_id] = True
        save_db(db)

    bot.delete_message(msg.chat.id, wait.message_id)

    if hd_pic:
        try:
            bot.send_photo(msg.chat.id, hd_pic, caption=text, parse_mode="HTML")
        except:
            bot.send_message(msg.chat.id, text)
    else:
        bot.send_message(msg.chat.id, text)

    bot.send_message(
        msg.chat.id,
        "✅ <b>Done!</b>",
        reply_markup=main_keyboard(msg.from_user.id)
    )


# ============ MY STATUS ============
@bot.message_handler(func=lambda m: m.text == "👤 My Status")
def my_status(msg):
    user_id = str(msg.from_user.id)
    used = db["used"].get(user_id, False)

    if user_id == str(ADMIN_ID):
        status = "👑 <b>Admin — Unlimited</b>"
    elif used:
        status = "❌ <b>Used — 0 searches left</b>"
    else:
        status = "✅ <b>Available — 1 search left</b>"

    bot.send_message(
        msg.chat.id,
        f"👤 <b>Your Status</b>\n\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"📊 Status: {status}",
        reply_markup=main_keyboard(msg.from_user.id)
    )


# ============ HELP ============
@bot.message_handler(func=lambda m: m.text == "❓ Help")
def help_cmd(msg):
    text = (
        "❓ <b>How to Use</b>\n\n"
        "1️⃣ <b>Search Profile</b> dabao\n"
        "2️⃣ Username bhejo (bina @)\n"
        "3️⃣ Profile info milega\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "📌 Normal users: <b>1 free search</b>\n"
        "📌 Admin: <b>Unlimited</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👑 Contact: {HELP_USERNAME}"
    )
    bot.send_message(msg.chat.id, text, reply_markup=main_keyboard(msg.from_user.id))


# ============ ADMIN PANEL ============
@bot.message_handler(func=lambda m: m.text == "👑 Admin Panel" and m.from_user.id == ADMIN_ID)
def admin_panel(msg):
    bot.send_message(
        msg.chat.id,
        "👑 <b>Admin Panel</b>\n\nChoose an option:",
        reply_markup=admin_keyboard()
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("adm_"))
def admin_callback(call):
    if call.from_user.id != ADMIN_ID:
        return

    if call.data == "adm_stats":
        total = len(db["used"])
        used_count = sum(1 for v in db["used"].values() if v)
        available = total - used_count
        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            f"📊 <b>Bot Stats</b>\n\n"
            f"👥 Total Users: <b>{total}</b>\n"
            f"✅ Used: <b>{used_count}</b>\n"
            f"🎁 Available: <b>{available}</b>"
        )

    elif call.data == "adm_reset":
        bot.answer_callback_query(call.id)
        sent = bot.send_message(call.message.chat.id, "🔄 Send user ID to reset:")
        bot.register_next_step_handler(sent, reset_user)

    elif call.data == "adm_broadcast":
        bot.answer_callback_query(call.id)
        sent = bot.send_message(call.message.chat.id, "📢 Send message to broadcast:")
        bot.register_next_step_handler(sent, do_broadcast)


def reset_user(msg):
    if msg.from_user.id != ADMIN_ID:
        return
    target = msg.text.strip()
    if target in db["used"]:
        db["used"][target] = False
        save_db(db)
        bot.send_message(msg.chat.id, f"✅ Reset: <code>{target}</code>")
    else:
        bot.send_message(msg.chat.id, "❌ User not found")


def do_broadcast(msg):
    if msg.from_user.id != ADMIN_ID:
        return
    success = 0
    fail = 0
    for uid in db["used"].keys():
        try:
            bot.send_message(int(uid), msg.text)
            success += 1
            time.sleep(0.05)
        except:
            fail += 1
    bot.send_message(ADMIN_ID, f"📢 <b>Broadcast Done</b>\n\n✅ Sent: {success}\n❌ Failed: {fail}")


# ============ FALLBACK ============
@bot.message_handler(func=lambda m: True, content_types=['text'])
def fallback(msg):
    bot.send_message(
        msg.chat.id,
        "ℹ️ Use the buttons below 👇",
        reply_markup=main_keyboard(msg.from_user.id)
    )


# ============ RUN ============
print("=" * 50)
print("📸 INSTA OSINT BOT — PREMIUM")
print("=" * 50)
print("Admin ID:", ADMIN_ID)
print("Bot started...")
print("=" * 50)
bot.infinity_polling()
