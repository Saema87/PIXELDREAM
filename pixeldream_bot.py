"""
╔══════════════════════════════════════════╗
║   PixelDream Bot — @AI_Newz_Hub          ║
║   Free AI Image Generator Telegram Bot   ║
╚══════════════════════════════════════════╝

Powered by Pollinations.ai — no paid API needed.
"""

import logging
import os
import sys
import requests
import urllib.parse
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

# ─── CONFIG ────────────────────────────────────────────
# Railway: set BOT_TOKEN in your Railway environment variables
# Local:   replace the string below with your token
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
CHANNEL   = os.environ.get("CHANNEL", "@AI_Newz_Hub")

if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
    print("❌ ERROR: BOT_TOKEN not set! Add it in Railway environment variables.")
    sys.exit(1)
# ───────────────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

STYLES = {
    "🎯 Auto":          "",
    "📸 Photorealistic": "photorealistic, hyperdetailed, 8K photography",
    "🎌 Anime":          "anime style, vibrant, studio ghibli",
    "🖼 Oil Painting":   "oil painting, impressionist brushstrokes",
    "💧 Watercolor":     "watercolor illustration, soft pastel tones",
    "🌆 Cyberpunk":      "cyberpunk, neon glow, dark futuristic",
    "🐉 Fantasy":        "epic fantasy digital art, dramatic lighting",
    "✏️ Sketch":         "pencil sketch, detailed, black and white",
    "🧊 3D Render":      "3D render, octane render, cinematic CGI",
}

SIZES = {
    "◻️ Square":    ("768", "768"),
    "📱 Portrait":  ("512", "768"),
    "🖥 Landscape": ("768", "512"),
    "🎬 Wide 16:9": ("1024", "576"),
}

MODELS = {
    "⚡ Flux":       "flux",
    "🚀 Turbo":      "turbo",
    "🤖 GPT Image":  "gptimage",
    "🌊 Seedream":   "seedream",
}

# Store user preferences
user_prefs = {}

def get_prefs(user_id):
    return user_prefs.setdefault(user_id, {
        "style": "",
        "size":  ("768", "768"),
        "model": "flux",
    })

def build_image_url(prompt, prefs):
    style = prefs.get("style", "")
    w, h  = prefs.get("size", ("768", "768"))
    model = prefs.get("model", "flux")
    full  = f"{prompt}, {style}" if style else prompt
    encoded = urllib.parse.quote(full)
    import random
    seed = random.randint(1, 999999)
    return f"https://image.pollinations.ai/prompt/{encoded}?width={w}&height={h}&model={model}&seed={seed}&referrer=pixeldream_bot"


# ─── COMMANDS ──────────────────────────────────────────

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.first_name
    text = (
        f"🌸 *Welcome to PixelDream, {user}!*\n\n"
        "I turn your words into stunning AI images — *completely free!*\n\n"
        "*How to use:*\n"
        "• Just send me any text prompt\n"
        "• I'll generate an image in seconds\n\n"
        "*Commands:*\n"
        "🎨 /style — Change art style\n"
        "📐 /size — Change image size\n"
        "🤖 /model — Switch AI model\n"
        "ℹ️ /settings — View current settings\n"
        "❓ /help — Tips for great prompts\n\n"
        f"_Powered by Pollinations.ai • {CHANNEL}_"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def help_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = (
        "💡 *Tips for great prompts:*\n\n"
        "✅ Be descriptive:\n"
        "_A glowing forest at midnight, bioluminescent mushrooms, fireflies_\n\n"
        "✅ Add lighting:\n"
        "_golden hour, cinematic lighting, soft shadows_\n\n"
        "✅ Add quality tags:\n"
        "_8K, hyperdetailed, masterpiece, sharp focus_\n\n"
        "✅ Mention mood:\n"
        "_dreamy, dramatic, peaceful, mysterious_\n\n"
        "🎨 Use /style to pick an art style first!\n\n"
        "*Example prompts:*\n"
        "• `A cyberpunk city at night, neon signs, rainy streets`\n"
        "• `A cute cat astronaut floating in space, cartoon style`\n"
        "• `Ancient Japanese temple, cherry blossoms, misty morning`\n\n"
        f"_— {CHANNEL}_"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def style_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"style|{val}")]
        for name, val in STYLES.items()
    ]
    await update.message.reply_text(
        "🎨 *Choose an Art Style:*",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def size_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"size|{w}|{h}")]
        for name, (w, h) in SIZES.items()
    ]
    await update.message.reply_text(
        "📐 *Choose Image Size:*",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def model_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"model|{val}")]
        for name, val in MODELS.items()
    ]
    await update.message.reply_text(
        "🤖 *Choose AI Model:*",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def settings_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid   = update.effective_user.id
    prefs = get_prefs(uid)
    style = next((k for k, v in STYLES.items() if v == prefs["style"]), "🎯 Auto")
    size  = next((k for k, v in SIZES.items() if v == prefs["size"]), "◻️ Square")
    model = next((k for k, v in MODELS.items() if v == prefs["model"]), "⚡ Flux")
    await update.message.reply_text(
        f"⚙️ *Your Current Settings:*\n\n"
        f"🎨 Style: {style}\n"
        f"📐 Size: {size}\n"
        f"🤖 Model: {model}\n\n"
        "_Send any prompt to generate an image!_",
        parse_mode="Markdown"
    )


# ─── BUTTON CALLBACKS ──────────────────────────────────

async def button(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid  = query.from_user.id
    data = query.data.split("|")

    if data[0] == "style":
        get_prefs(uid)["style"] = data[1]
        label = next((k for k, v in STYLES.items() if v == data[1]), "Auto")
        await query.edit_message_text(f"✅ Style set to *{label}*\n\nNow send me a prompt!", parse_mode="Markdown")

    elif data[0] == "size":
        get_prefs(uid)["size"] = (data[1], data[2])
        label = next((k for k, v in SIZES.items() if v == (data[1], data[2])), "Square")
        await query.edit_message_text(f"✅ Size set to *{label}*\n\nNow send me a prompt!", parse_mode="Markdown")

    elif data[0] == "model":
        get_prefs(uid)["model"] = data[1]
        label = next((k for k, v in MODELS.items() if v == data[1]), "Flux")
        await query.edit_message_text(f"✅ Model set to *{label}*\n\nNow send me a prompt!", parse_mode="Markdown")

    elif data[0] == "regen":
        # Re-generate with same prompt
        prompt = "|".join(data[1:])
        await query.edit_message_caption(
            caption=f"🔄 Regenerating: _{prompt}_\n\n⏳ Please wait...",
            parse_mode="Markdown"
        )
        await generate_and_send(query.message, uid, prompt, ctx, is_regen=True)


# ─── IMAGE GENERATION ──────────────────────────────────

async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    prompt = update.message.text.strip()
    if not prompt:
        return
    uid = update.effective_user.id

    # Show typing + status
    await ctx.bot.send_chat_action(update.effective_chat.id, "upload_photo")
    status = await update.message.reply_text(
        f"🎨 Generating: _{prompt}_\n\n⏳ Please wait 15–40 seconds...",
        parse_mode="Markdown"
    )

    await generate_and_send(status, uid, prompt, ctx, is_status=status)


async def generate_and_send(status_msg, uid, prompt, ctx, is_status=None, is_regen=False):
    prefs = get_prefs(uid)
    url   = build_image_url(prompt, prefs)

    # Fetch image from Pollinations
    try:
        resp = requests.get(url, timeout=90)
        resp.raise_for_status()

        if "image" not in resp.headers.get("content-type", ""):
            raise ValueError("Response is not an image")

        # Build caption
        style = next((k for k, v in STYLES.items() if v == prefs["style"]), "🎯 Auto")
        model = next((k for k, v in MODELS.items() if v == prefs["model"]), "⚡ Flux")
        caption = (
            f"🖼 *{prompt[:80]}{'...' if len(prompt)>80 else ''}*\n\n"
            f"🎨 Style: {style} | 🤖 {model}\n"
            f"_— {CHANNEL}_"
        )

        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Regenerate", callback_data=f"regen|{prompt[:200]}"),
            InlineKeyboardButton("🎨 Change Style", callback_data="menu|style"),
        ]])

        # Delete status message and send image
        chat_id = status_msg.chat.id
        if is_status:
            await is_status.delete()

        await ctx.bot.send_photo(
            chat_id=chat_id,
            photo=resp.content,
            caption=caption,
            parse_mode="Markdown",
            reply_markup=keyboard
        )

    except requests.Timeout:
        await _edit_or_reply(status_msg, is_status,
            "⏰ Generation timed out. Please try again with a simpler prompt.")

    except Exception as e:
        logging.error(f"Generation error: {e}")
        await _edit_or_reply(status_msg, is_status,
            f"❌ Something went wrong. Please try again!\n\n_Error: {str(e)[:100]}_")


async def _edit_or_reply(msg, status, text):
    try:
        if status:
            await status.edit_text(text, parse_mode="Markdown")
        else:
            await msg.reply_text(text, parse_mode="Markdown")
    except:
        pass


# ─── MAIN ──────────────────────────────────────────────

def main():
    print("🌸 PixelDream Bot starting...")
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start",    start))
    app.add_handler(CommandHandler("help",     help_cmd))
    app.add_handler(CommandHandler("style",    style_cmd))
    app.add_handler(CommandHandler("size",     size_cmd))
    app.add_handler(CommandHandler("model",    model_cmd))
    app.add_handler(CommandHandler("settings", settings_cmd))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Bot is running! Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
