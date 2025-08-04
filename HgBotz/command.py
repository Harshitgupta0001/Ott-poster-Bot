import requests
from pyrogram import Client, filters, errors, types
from config import HgBotz, AUTH_CHANNEL
import os, asyncio, re, time, sys, random
from .database import total_user, getid, delete, insert
from pyrogram.errors import *
from pyrogram.types import *
from Script import script
import aiohttp
import json
from pyrogram.enums import ChatAction, ChatMemberStatus, ChatType
from pyrogram.types import Message


# GPT API endpoint
API_URL = "https://test-seven-zeta-94.vercel.app/api/riya?query="
BOT_API_URL = f"https://api.telegram.org/bot{HgBotz.BOT_TOKEN}"


# Sticker packs
STICKER_PACKS = [
    "dArGyOv_by_sticbot",
    "ts_pack_2_by_TgEmojis_bot",
    "Cumtieesss"
]

# File to store group settings
GROUP_SETTINGS_FILE = "group_settings.json"

# Load group settings from file
def load_group_settings():
    if os.path.exists(GROUP_SETTINGS_FILE):
        try:
            with open(GROUP_SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

# Save group settings to file
def save_group_settings(settings):
    with open(GROUP_SETTINGS_FILE, 'w') as f:
        json.dump(settings, f)

# Initialize group settings
group_settings = load_group_settings()

async def get_stickers_from_pack(set_name):
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{BOT_API_URL}/getStickerSet?name={set_name}") as resp:
            data = await resp.json()
            if data.get("ok"):
                return data["result"]["stickers"]
            else:
                return None

@Client.on_message(filters.sticker)
async def reply_random_sticker(bot, message: Message):
    selected_pack = random.choice(STICKER_PACKS)
    stickers = await get_stickers_from_pack(selected_pack)

    if not stickers:  
        return await message.reply(f"❌ `{selected_pack}` pack load nahi ho paaya.")  

    random_sticker = random.choice(stickers)  
    await asyncio.sleep(1)  
    await message.reply_sticker(random_sticker["file_id"])

async def fetch_reply_from_riya(query: str) -> str:
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(API_URL + query) as response:
                return await response.text()
        except Exception as e:
            return f"⚠️ Error: {e}"

@Client.on_message(filters.command("chatbot") & filters.group)
async def chatbot_toggle(client, message: Message):
    # Check admin status
    user = await client.get_chat_member(message.chat.id, message.from_user.id)
    if user.status not in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
        return await message.reply("Baby Sbke same Kya Bat Karna Dm Me Aao 💦")
    
    if len(message.command) < 2:
        return await message.reply("Usage: `/chatbot on` or `/chatbot off`")
    
    command = message.command[1].lower()
    group_id = str(message.chat.id)
    
    if command == "on":
        group_settings[group_id] = True
        save_group_settings(group_settings)
        await message.reply("Thanks U Janu Ab Hum Freely Bat Kae Skte He ")
    elif command == "off":
        group_settings[group_id] = False
        save_group_settings(group_settings)
        await message.reply("Ooo Mujh Band Kar Dia 🫠 Dm. Me Aao")
    else:
        await message.reply("Invalid command. Use `/chatbot on` or `/chatbot off`")

@Client.on_message(filters.group & (filters.reply | filters.mentioned))
async def handle_group_message(client, message: Message):
    
    group_id = str(message.chat.id)
    
    # Check if chatbot is enabled (default to True if not set)
    if not group_settings.get(group_id, True):
        return
    
    # Verify if the mention/reply is for our bot
    if message.reply_to_message:
        replied_user = message.reply_to_message.from_user
        if replied_user and replied_user.id == (await client.get_me()).id:
            # This is a reply to our bot
            pass
        else:
            return
    
    elif (await client.get_me()).username:
        if f"@{(await client.get_me()).username}" not in message.text:
            return
    else:
        return
    
    user_text = message.text.strip()  
    await client.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)  
    await asyncio.sleep(2)  
    reply = await fetch_reply_from_riya(user_text)  
    await message.reply_text(reply)
    await client.send_message(chat_id=HgBotz.LOG_CHANNEL, text=f"<a href='tg://openmessage?user_id={message.from_user.id}'>{message.from_user.first_name}</a> :- {user_text} \n\n reply:- {reply}") 


@Client.on_message(filters.private & filters.text & ~filters.command(["stats", "broadcast", "send"]))
async def handle_private_message(client, message):
    user_id = int(message.from_user.id)
    await insert(user_id)
    user_text = message.text.strip() 
    await client.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
    await asyncio.sleep(2)
    reply = await fetch_reply_from_riya(user_text)
    await message.reply_text(reply)
    await client.send_message(chat_id=HgBotz.LOG_CHANNEL, text=f"<a href='tg://openmessage?user_id={message.from_user.id}'>{message.from_user.first_name}</a> :- {user_text} \n\n reply:- {reply}") 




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
