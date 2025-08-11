import requests
import base64
from pyrogram import Client, filters, errors, types
from config import HgBotz, AUTH_CHANNEL
import os, asyncio, re, time, sys, random 
from .database import total_user, getid, delete, insert, increase_msg_count, is_premium, set_premium, users, premium
from pyrogram.errors import *
from pyrogram.types import *
from Script import script
import aiohttp
import json
from pyrogram.enums import ChatAction, ChatMemberStatus, ChatType
from pyrogram.types import Message



RAZORPAY_KEY_ID = "rzp_live_KJfQNNCsxQ5WsP"
RAZORPAY_KEY_SECRET = "J9i0SkYmh27XW1FMrhLFDIhM"
auth_header = base64.b64encode(f"{RAZORPAY_KEY_ID}:{RAZORPAY_KEY_SECRET}".encode()).decode()

API_URL = "https://test-seven-zeta-94.vercel.app/api/riya?query="
BOT_API_URL = f"https://api.telegram.org/bot{HgBotz.BOT_TOKEN}"

STICKER_PACKS = [
    "dArGyOv_by_sticbot",
    "ts_pack_2_by_TgEmojis_bot",
    "Cumtieesss"
]

BASIC_IMAGES = [
    "https://envs.sh/hHq.jpg/HGBOTZ.jpg",
    "https://envs.sh/hH0.jpg/HGBOTZ.jpg",
    "https://envs.sh/hHS.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHW.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHB.jpg/HGBOTZ.jpg", 
    # add your basic images here
]

PREMIUM_IMAGES = [
    "https://envs.sh/hHI.jpg/HGBOTZ.jpg",
    "https://i.ibb.co/spB8z9Gh/photo-2025-06-26-09-55-37-7536949146645692436.jpg",
    "https://envs.sh/hHn.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHT.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHp.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHA.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hH_.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHj.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHc.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHZ.jpg/HGBOTZ.jpg",
    "https://envs.sh/hHL.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hH5.jpg/HGBOTZ.jpg", 
    "https://envs.sh/hHG.jpg/HGBOTZ.jpg",
    "https://envs.sh/hHK.jpg/HGBOTZ.jpg", 
    # add your premium images here
]


PAYMENTS = {}  # payment_id -> user_id mapping in memory

# === Helpers ===

async def get_stickers_from_pack(set_name):
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{BOT_API_URL}/getStickerSet?name={set_name}") as resp:
            data = await resp.json()
            if data.get("ok"):
                return data["result"]["stickers"]

async def fetch_reply_from_riya(query: str) -> str:
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(API_URL + query) as response:
                return await response.text()
        except Exception as e:
            return f"⚠️ Error: {e}"


# === Sticker reply handler

@Client.on_message(filters.sticker)
async def reply_random_sticker(bot, message: Message):
    selected_pack = random.choice(STICKER_PACKS)
    stickers = await get_stickers_from_pack(selected_pack)
    if not stickers:
        return await message.reply(f"❌ `{selected_pack}` pack load nahi ho paaya.")
    random_sticker = random.choice(stickers)
    await asyncio.sleep(1)
    await message.reply_sticker(random_sticker["file_id"])


# === Chat handler with limit and premium check

@Client.on_message(filters.private & filters.text & ~filters.command(["stats", "broadcast", "premium", "add_premium", "reset_count", "rem_premium"]))
async def handle_private_message(client, message):
    user_id = message.from_user.id
    await insert(user_id)
    premium = await is_premium(user_id)
    count = await increase_msg_count(user_id)

    if not premium and count > 20:
        buttons = [
            [InlineKeyboardButton("💳 Buy ₹49", callback_data="pay_49")],
            [InlineKeyboardButton("💳 Buy ₹199", callback_data="pay_199")],
            [InlineKeyboardButton("💳 Buy ₹499", callback_data="pay_499")]
        ]
        return await message.reply(
            script.PREMIUM_TXT,
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    # 📸 Check if user asked for image
    text = message.text.lower()
    await client.send_chat_action(message.chat.id, ChatAction.TYPING) 
    await asyncio.sleep(3)
    if any(word in text for word in ["photo", "pic", "picture", "image", "img", "nudes", "nude", "boobs", "chut", "choot", "xxx", "sex"]):
        if premium:
            img_url = random.choice(PREMIUM_IMAGES)
            return await message.reply_photo(img_url)
        else:
            img_url = random.choice(BASIC_IMAGES)
            buttons = [
                [InlineKeyboardButton("💎 Get Premium", callback_data="show_payment_options")]
            ]
            return await message.reply_photo(
                img_url,
                caption="**You Are Not My Premium Hubby 💦 Click and Get Premium Access Of My photos 💦**",
                reply_markup=InlineKeyboardMarkup(buttons)
            )

    await client.send_chat_action(message.chat.id, ChatAction.TYPING)
    reply = await fetch_reply_from_riya(message.text.strip())
    await message.reply_text(reply)
    await client.send_message(chat_id=HgBotz.LOG_CHANNEL, text=f"<a href='tg://openmessage?user_id={message.from_user.id}'>{message.from_user.first_name}</a> :- {text} \n\n reply:- {reply}") 



# === Payment button handler

@Client.on_callback_query(filters.regex(r"^pay_\d+$"))
async def handle_payment_button(client, query):
    amount_rs = int(query.data.replace("pay_", ""))
    amount_paise = amount_rs * 100
    name = re.sub(r'[^a-zA-Z0-9 ]', '', query.from_user.first_name or "User")
    email = f"user{query.from_user.id}@testmail.com"

    payment = create_payment_link(amount_paise, name, email)
    if "error" in payment:
        return await query.message.edit_text(f"❌ Payment link failed: {payment['error']}")

    payment_id = payment["id"]
    payment_url = payment["short_url"]
    PAYMENTS[payment_id] = query.from_user.id

    buttons = [
        [InlineKeyboardButton("💳 Pay Now", url=payment_url)],
        [InlineKeyboardButton("🔄 Check Payment", callback_data=f"chk_{payment_id}")]
    ]
    await query.message.edit_text(
        f"💳 Pay ₹{amount_rs} here.\nAfter payment, click Check Payment.",
        reply_markup=InlineKeyboardMarkup(buttons)
    )


# === Check payment callback

@Client.on_callback_query(filters.regex(r"^chk_.+"))
async def check_payment(client, query):
    payment_id = query.data.replace("chk_", "")
    user_id = PAYMENTS.get(payment_id)

    if not user_id:
        return await query.answer("⚠️ No matching payment found.", show_alert=True)

    status_data = fetch_payment_status(payment_id)
    status = status_data.get("status", "unknown")
    amount = status_data.get("amount", "Unknown")  # Payment amount

    if status == "paid":
        await set_premium(user_id)
        await query.message.edit_text("✅ Payment received! You are now premium 🎉")
        await client.send_message(
            chat_id=HgBotz.premiumlog,
            text=f"💎 User [{user_id}](tg://user?id={user_id}) is now **Premium**\n💰 Amount: `{amount}`",
            disable_web_page_preview=True
        )
    elif status == "created":
        await query.answer("⏳ Payment not completed yet.", show_alert=True)
    else:
        await query.answer(f"⚠️ Payment status: {status}", show_alert=True)


# === Razorpay functions

def create_payment_link(amount, name, email):
    url = "https://api.razorpay.com/v1/payment_links"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Basic {auth_header}"
    }
    payload = {
        "amount": amount,
        "currency": "INR",
        "accept_partial": False,
        "description": "Premium Membership",
        "customer": {"name": name, "email": email},
        "notify": {"sms": False, "email": False}
    }
    r = requests.post(url, headers=headers, json=payload)
    try:
        data = r.json()
    except Exception:
        return {"error": f"Invalid JSON response: {r.text}"}
    if "error" in data:
        err = data["error"]
        return {"error": f"{err.get('code', 'UNKNOWN')} - {err.get('description', 'No description')}"}
    return data

def fetch_payment_status(payment_id):
    url = f"https://api.razorpay.com/v1/payment_links/{payment_id}"
    headers = {"Authorization": f"Basic {auth_header}"}
    r = requests.get(url, headers=headers)
    return r.json()



PAYMENT_BUTTONS = InlineKeyboardMarkup(
    [[InlineKeyboardButton("💎 Buy Premium", callback_data="show_payment_options")]]
)


# Optional: handle the callback to show payment options

@Client.on_callback_query(filters.regex("show_payment_options"))
async def show_payment_options(client, query):
    buttons = [
        [InlineKeyboardButton("💳 Buy ₹49", callback_data="pay_49")],
        [InlineKeyboardButton("💳 Buy ₹199", callback_data="pay_199")],
        [InlineKeyboardButton("💳 Buy ₹499", callback_data="pay_499")],
    ]
    await client.send_message(
    chat_id=query.message.chat.id,
    text="Choose your premium plan:",
    reply_markup=InlineKeyboardMarkup(buttons)
    )



# /premium → list all premium users
@Client.on_message(filters.command("premium") & filters.user(HgBotz.ADMIN))
async def list_premium_users(client: Client, message: Message):
    all_premium = premium.find({})
    premium_list = []
    async for user in all_premium:
        premium_list.append(str(user["_id"]))
    if not premium_list:
        return await message.reply("📭 No premium users found.")
    await message.reply("💎 **Premium Users:**\n" + "\n".join(premium_list))

# /add_premium <user_id>
@Client.on_message(filters.command("add_premium") & filters.user(HgBotz.ADMIN))
async def add_premium_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        return await message.reply("⚠️ Usage: `/add_premium user_id`", quote=True)
    try:
        user_id = int(message.command[1])
    except ValueError:
        return await message.reply("❌ Invalid user ID.")
    await set_premium(user_id)
    await message.reply(f"✅ User `{user_id}` is now **Premium**.")

# /rem_premium <user_id>
@Client.on_message(filters.command("rem_premium") & filters.user(HgBotz.ADMIN))
async def remove_premium_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        return await message.reply("⚠️ Usage: `/rem_premium user_id`", quote=True)
    try:
        user_id = int(message.command[1])
    except ValueError:
        return await message.reply("❌ Invalid user ID.")
    await premium.delete_one({"_id": user_id})
    await message.reply(f"🚫 User `{user_id}` removed from **Premium** list.")

# /reset_count → reset message count for all users
@Client.on_message(filters.command("reset_count") & filters.user(HgBotz.ADMIN))
async def reset_all_counts(client: Client, message: Message):
    await users.update_many({}, {"$set": {"msg_count": 0}})
    await message.reply("🔄 All users' message counts have been reset to **0**.")


@Client.on_message(filters.private & filters.user(HgBotz.ADMIN)  & filters.command(["stats"]))
async def all_db_users_here(client, message):
    start_t = time.time()
    rkn = await message.reply_text("Processing...")
    uptime = time.strftime("%Hh%Mm%Ss", time.gmtime(time.time() - client.uptime))    
    total_users = await total_user()
    end_t = time.time()
    time_taken_s = (end_t - start_t) * 1000
    await rkn.edit(text=f"**--Bot Processed--** \n\n**Bot Started UpTime:** {uptime} \n**Bot Current Ping:** `{time_taken_s:.3f} ᴍꜱ` \n**All Bot Users:** `{total_users}`")


@Client.on_message(filters.private & filters.user(HgBotz.ADMIN) & filters.command(["broadcast"]))
async def broadcast(bot, message):
    if (message.reply_to_message):
        rkn = await message.reply_text("Bot Processing.\nI am checking all bot users.")
        all_users = await getid()
        tot = await total_user()
        success = 0
        failed = 0
        deactivated = 0
        blocked = 0
        await rkn.edit(f"bot ʙʀᴏᴀᴅᴄᴀsᴛɪɴɢ started...")
        async for user in all_users:
            try:
                time.sleep(1)
                await message.reply_to_message.copy(user['_id'])
                success += 1
            except errors.InputUserDeactivated:
                deactivated +=1
                await delete({"_id": user['_id']})
            except errors.UserIsBlocked:
                blocked +=1
                await delete({"_id": user['_id']})
            except Exception as e:
                failed += 1
                await delete({"_id": user['_id']})
                pass
            try:
                await rkn.edit(f"<u>ʙʀᴏᴀᴅᴄᴀsᴛ ᴘʀᴏᴄᴇssɪɴɢ</u>\n\n• ᴛᴏᴛᴀʟ ᴜsᴇʀs: {tot}\n• sᴜᴄᴄᴇssғᴜʟ: {success}\n• ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs: {blocked}\n• ᴅᴇʟᴇᴛᴇᴅ ᴀᴄᴄᴏᴜɴᴛs: {deactivated}\n• ᴜɴsᴜᴄᴄᴇssғᴜʟ: {failed}")
            except FloodWait as e:
                await asyncio.sleep(t.x)
        await rkn.edit(f"<u>ʙʀᴏᴀᴅᴄᴀsᴛ ᴄᴏᴍᴘʟᴇᴛᴇᴅ</u>\n\n• ᴛᴏᴛᴀʟ ᴜsᴇʀs: {tot}\n• sᴜᴄᴄᴇssғᴜʟ: {success}\n• ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs: {blocked}\n• ᴅᴇʟᴇᴛᴇᴅ ᴀᴄᴄᴏᴜɴᴛs: {deactivated}\n• ᴜɴsᴜᴄᴄᴇssғᴜʟ: {failed}")
