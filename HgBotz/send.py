from pyrogram import Client, filters
from pyrogram.types import Message

@Client.on_message(filters.command("send") & filters.all)
async def send_message(bot: Client, message: Message):
    args = message.text.split(maxsplit=2)
    
    if len(args) < 3:
        return await message.reply("⚠️ Usage: `/send user_id message`", quote=True)

    user_id = args[1]
    user_msg = args[2]

    try:
        if message.reply_to_message:
            # Forward photo if replying to a photo
            if message.reply_to_message.photo:
                file_id = message.reply_to_message.photo.file_id
                caption = f"{user_msg}"
                await bot.send_photo(chat_id=int(user_id), photo=file_id, caption=caption)
            elif message.reply_to_message.document:
                file_id = message.reply_to_message.document.file_id
                caption = f"{user_msg}"
                await bot.send_document(chat_id=int(user_id), document=file_id, caption=caption)
            elif message.reply_to_message.video:
                file_id = message.reply_to_message.video.file_id
                caption = f"{user_msg}"
                await bot.send_video(chat_id=int(user_id), video=file_id, caption=caption)
            elif message.reply_to_message.sticker:
                file_id = message.reply_to_message.sticker.file_id
                await bot.send_sticker(chat_id=int(user_id), sticker=file_id)
            else:
                await bot.send_message(chat_id=int(user_id), text=user_msg)
        else:
            await bot.send_message(chat_id=int(user_id), text=user_msg)

        await message.reply("✅ Sent successfully.")
    except Exception as e:
        await message.reply(f"❌ Error: {e}")
