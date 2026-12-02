import os
import asyncio
from datetime import timedelta
from aiohttp import web

# Pyrogram इम्पोर्ट करने से पहले इवेंट लूप सेट करना ज़रूरी है
try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

from pyrogram import Client, filters
from pyrogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)
from pyrogram.enums import ChatMemberStatus
from pytgcalls import PyTgCalls
from pytgcalls.types import MediaStream
import yt_dlp

# ================= CONFIGURATION =================
API_ID = 38757312
API_HASH = "4773704c2ea52cf3ad58b602bb0872dd"
BOT_TOKEN = "9061296113:AAGQKAGL56AeAFULGpzCuf_7SmTd7IoYHRA"
STRING_SESSION = "1BVtsOLABu1dz2EgWyUncf7u-ZI-EhZRxw1bNeYaN3rSuup7nCHIw52x6VhW42q0fjQNnQqQI8v-BB3C2rc5MemYc9h3Z_REbyEpYl9puAVaXJSFsoImsj5_Zc-_tsIiwG9vwlw9j1z9v0BJfVFcIzgULl4IzY41tIo3__mu2Yzwxe6G0v3CMCrimLstYJZ9q15KZtaYm8UeK_bPPtnkCjGJlwJRgmYtYHeevEl_9B5nSPTNa13qT2CkKb80Ja0YUwNDNMVOZCtUi1U8ACyiWvvaEx7qcmEkbKxvKOt6DPJcwi3KUK1CrXe9DFHDhpTur3K8ZumyebsDXMnqEcOIVUNh8aCQ6BFo="

OWNER_ID = 8558515157
LOGGER_ID = -1004488242760

OWNER = "https://t.me/Rockmishra20"
SUPPORT = "https://t.me/Kalyug_0"
CHANNEL = "https://t.me/ANIME_KALYUG_183"
PHOTO_PATH = "12167.jpg"  # आपकी फोटो का पाथ
COOKIES_FILE = "cookies.txt"

# ================= CLIENTS SETUP =================
bot = Client(
    "AnimeKalyugBot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
)

assistant = Client(
    "AssistantAccount",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=STRING_SESSION,
)

call_py = PyTgCalls(assistant)

queues = {}


# ================= TEXTS & BUTTONS =================
def welcome_buttons(bot_username: str):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                text="➕ Add Me",
                url=f"https://t.me/{bot_username}?startgroup=true"
            ),
            InlineKeyboardButton(
                text="👥 Groups",
                callback_data="groups"
            )
        ],
        [
            InlineKeyboardButton(
                text="👑 Owner Account",
                url=OWNER
            ),
            InlineKeyboardButton(
                text="💬 Support Group",
                url=SUPPORT
            )
        ],
        [
            InlineKeyboardButton(
                text="❓ Help",
                callback_data="help"
            ),
            InlineKeyboardButton(
                text="📢 Updates Channel",
                url=CHANNEL
            )
        ]
    ])


def player_buttons():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⏸ Pause", callback_data="music_pause"),
            InlineKeyboardButton("▶️ Resume", callback_data="music_resume"),
            InlineKeyboardButton("⏭ Skip (Admin)", callback_data="music_skip"),
        ],
        [
            InlineKeyboardButton("⏹ Stop (Admin)", callback_data="music_stop"),
            InlineKeyboardButton("🗑 Close", callback_data="close_menu"),
        ]
    ])


WELCOME = """
🎧✨ 𝗪𝗘𝗟𝗖𝗢𝗠𝗘 𝗧𝗢 𝗔𝗡𝗜𝗠𝗘 𝗞𝗔𝗟𝗬𝗨𝗚 𝗠𝗨𝗦𝗜𝗖 𝗕𝗢𝗧 ✨🎧

❤️ Hello {name}!

🔥 Welcome to Anime Kalyug Music Bot!

🎶 Enjoy your favourite music and anime soundtracks.

⚡ Fast • Smooth • Powerful Music Experience

━━━━━━━━━━━━━━━━━━

👤 User: {name}

🎧 Bot: Anime Kalyug Music Bot

👑 Owner: @Rockmishra20

━━━━━━━━━━━━━━━━━━

💫 Add me to your group and enjoy!
"""

HELP = """
📖 ANIME KALYUG MUSIC BOT – HELP

🚀 /start - Start the bot
❓ /help - Open Help Menu

🎵 MUSIC COMMANDS (Group Voice Chat)
▶️ /play <song name or link> - Play music in VC
⏭ /skip - Skip current song (Admins Only)
⏸ /pause - Pause playback (Admins Only)
▶️ /resume - Resume playback (Admins Only)
⏹ /stop - Stop music & leave VC (Admins Only)

━━━━━━━━━━━━━━━━━━

👑 OWNER: @Rockmishra20
💬 SUPPORT: @Kalyug_0
"""


# ================= HELPER FUNCTIONS =================
async def is_admin(chat_id: int, user_id: int) -> bool:
    if user_id == OWNER_ID:
        return True
    try:
        member = await bot.get_chat_member(chat_id, user_id)
        return member.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]
    except Exception:
        return False


def format_duration(seconds: int) -> str:
    if not seconds:
        return "Live / Unknown"
    return str(timedelta(seconds=int(seconds)))


def extract_audio_info(query: str):
    ydl_opts = {
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "default_search": "ytsearch",
    }
    if os.path.exists(COOKIES_FILE):
        ydl_opts["cookiefile"] = COOKIES_FILE

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=False)
        if "entries" in info:
            info = info["entries"][0]
        return {
            "title": info.get("title", "Unknown Track"),
            "duration": format_duration(info.get("duration", 0)),
            "stream_url": info["url"],
            "webpage_url": info.get("webpage_url", ""),
        }


async def play_next(chat_id: int):
    if chat_id in queues and len(queues[chat_id]) > 0:
        queues[chat_id].pop(0)

    if chat_id in queues and len(queues[chat_id]) > 0:
        next_song = queues[chat_id][0]
        await call_py.play(chat_id, MediaStream(next_song["stream_url"]))
        caption = (
            f"🎶 **Now Playing**\n\n"
            f"📌 **Title:** [{next_song['title']}]({next_song['webpage_url']})\n"
            f"⏱ **Duration:** `{next_song['duration']}`\n"
            f"👤 **Requested by:** {next_song['requester']}\n"
            f"📑 **Queued Tracks:** `{len(queues[chat_id]) - 1}`"
        )
        if os.path.exists(PHOTO_PATH):
            await bot.send_photo(chat_id, photo=PHOTO_PATH, caption=caption, reply_markup=player_buttons())
        else:
            await bot.send_message(chat_id, caption, reply_markup=player_buttons())
    else:
        queues.pop(chat_id, None)
        try:
            await call_py.leave_call(chat_id)
        except Exception:
            pass


# ================= COMMAND HANDLERS =================
@bot.on_message(filters.command("start"))
async def start_cmd(client: Client, message: Message):
    name = message.from_user.first_name if message.from_user else "User"
    me = await client.get_me()
    caption = WELCOME.format(name=name)

    if os.path.exists(PHOTO_PATH):
        await message.reply_photo(
            photo=PHOTO_PATH,
            caption=caption,
            reply_markup=welcome_buttons(me.username),
        )
    else:
        await message.reply_text(
            text=caption,
            reply_markup=welcome_buttons(me.username),
        )


@bot.on_message(filters.command("help"))
async def help_cmd(client: Client, message: Message):
    me = await client.get_me()
    await message.reply_text(HELP, reply_markup=welcome_buttons(me.username))


@bot.on_message(filters.command("play") & filters.group)
async def play_cmd(client: Client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text("❌ कृपया गाने का नाम या YouTube लिंक लिखें।")

    query = " ".join(message.command[1:])
    status_msg = await message.reply_text("🔎 गाना खोजा जा रहा है...")

    try:
        loop = asyncio.get_running_loop()
        song = await loop.run_in_executor(None, extract_audio_info, query)
        song["requester"] = message.from_user.mention if message.from_user else "Member"
    except Exception as e:
        return await status_msg.edit_text(f"❌ गाना लोड करने में समस्या आई:\n`{e}`")

    chat_id = message.chat.id

    if chat_id not in queues:
        queues[chat_id] = []

    queues[chat_id].append(song)

    if len(queues[chat_id]) == 1:
        try:
            await call_py.play(chat_id, MediaStream(song["stream_url"]))
            await status_msg.delete()
            caption = (
                f"🎧 **Anime Kalyug Music Player**\n\n"
                f"🎵 **Playing:** [{song['title']}]({song['webpage_url']})\n"
                f"⏱ **Duration:** `{song['duration']}`\n"
                f"👤 **Requested by:** {song['requester']}\n"
                f"📊 **Status:** Playing in Voice Chat"
            )
            if os.path.exists(PHOTO_PATH):
                await message.reply_photo(photo=PHOTO_PATH, caption=caption, reply_markup=player_buttons())
            else:
                await message.reply_text(caption, reply_markup=player_buttons())
        except Exception as e:
            queues.pop(chat_id, None)
            await status_msg.edit_text(f"❌ Voice Chat से कनेक्ट नहीं हो पाया।\nError: `{e}`")
    else:
        await status_msg.edit_text(
            f"✅ **Queue में जोड़ा गया (#{len(queues[chat_id]) - 1})**\n"
            f"🎵 **Song:** {song['title']}"
        )


@bot.on_message(filters.command("skip") & filters.group)
async def skip_cmd(client: Client, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id):
        return await message.reply_text("🚫 सिर्फ ग्रुप **Admins** ही गाना स्किप कर सकते हैं!")
    chat_id = message.chat.id
    if chat_id not in queues or not queues[chat_id]:
        return await message.reply_text("❌ अभी कोई गाना नहीं चल रहा है।")
    await message.reply_text(f"⏭ **{message.from_user.first_name}** ने गाना स्किप किया।")
    await play_next(chat_id)


@bot.on_message(filters.command("pause") & filters.group)
async def pause_cmd(client: Client, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id):
        return await message.reply_text("🚫 सिर्फ ग्रुप **Admins** ही म्यूजिक पॉज कर सकते हैं!")
    await call_py.pause_stream(message.chat.id)
    await message.reply_text("⏸ म्यूजिक पॉज कर दिया गया है।")


@bot.on_message(filters.command("resume") & filters.group)
async def resume_cmd(client: Client, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id):
        return await message.reply_text("🚫 सिर्फ ग्रुप **Admins** ही म्यूजिक रिज्यूम कर सकते हैं!")
    await call_py.resume_stream(message.chat.id)
    await message.reply_text("▶️ म्यूजिक फिर से शुरू कर दिया गया है।")


@bot.on_message(filters.command("stop") & filters.group)
async def stop_cmd(client: Client, message: Message):
    if not await is_admin(message.chat.id, message.from_user.id):
        return await message.reply_text("🚫 सिर्फ ग्रुप **Admins** ही म्यूजिक बंद कर सकते हैं!")
    chat_id = message.chat.id
    queues.pop(chat_id, None)
    await call_py.leave_call(chat_id)
    await message.reply_text("⏹ म्यूजिक बंद कर दिया गया है और असिस्टेंट VC से बाहर आ गया है।")


@bot.on_callback_query()
async def callback_handler(client: Client, callback: CallbackQuery):
    data = callback.data
    chat_id = callback.message.chat.id
    user_id = callback.from_user.id

    if data == "help":
        await callback.message.reply_text(HELP)
        return await callback.answer()

    elif data == "groups":
        return await callback.answer(
            "👥 Anime Kalyug Music Bot को ग्रुप में जोड़ने के लिए ऊपर '➕ Add Me' बटन दबाएँ।",
            show_alert=True,
        )

    elif data == "close_menu":
        if await is_admin(chat_id, user_id):
            await callback.message.delete()
        else:
            await callback.answer("🚫 सिर्फ Admins इस पैनल को बंद कर सकते हैं!", show_alert=True)
        return

    if data in ["music_pause", "music_resume", "music_skip", "music_stop"]:
        if not await is_admin(chat_id, user_id):
            return await callback.answer("🚫 सिर्फ ग्रुप Admins ही इस बटन का उपयोग कर सकते हैं!", show_alert=True)

        if data == "music_pause":
            await call_py.pause_stream(chat_id)
            await callback.answer("⏸ म्यूजिक पॉज किया गया")
            await callback.message.reply_text(f"⏸ **{callback.from_user.first_name}** ने गाना पॉज किया।")

        elif data == "music_resume":
            await call_py.resume_stream(chat_id)
            await callback.answer("▶️ म्यूजिक रिज्यूम किया गया")
            await callback.message.reply_text(f"▶️ **{callback.from_user.first_name}** ने गाना रिज्यूम किया।")

        elif data == "music_skip":
            await callback.answer("⏭ अगला गाना चलाया जा रहा है...")
            await callback.message.reply_text(f"⏭ **{callback.from_user.first_name}** ने गाना स्किप किया।")
            await play_next(chat_id)

        elif data == "music_stop":
            queues.pop(chat_id, None)
            await call_py.leave_call(chat_id)
            await callback.answer("⏹ प्लेबैक बंद किया गया")
            await callback.message.reply_text(f"⏹ **{callback.from_user.first_name}** ने म्यूजिक बंद कर दिया।")


@call_py.on_stream_end()
async def on_stream_end_handler(client: PyTgCalls, update):
    await play_next(update.chat_id)


async def web_server():
    async def handle(request):
        return web.Response(text="Anime Kalyug Music Bot is running!")

    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


async def main():
    await web_server()
    await bot.start()
    await assistant.start()
    await call_py.start()
    print("✅ Anime Kalyug Music Bot सफलतापूर्वक चालू हो गया है!")
    await asyncio.Event().wait()


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
            
