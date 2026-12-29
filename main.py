# Assignment 13: Telegram-Render. FastAPI receives Telegram's updates on /webhook.
import hashlib
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

from bot import WELCOME, respond

# Both values come from the environment, never from the code. Render sets the second one itself.
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
PUBLIC_URL = os.environ.get("RENDER_EXTERNAL_URL") or os.environ.get("PUBLIC_URL", "")
if not BOT_TOKEN:
    raise SystemExit("Set the BOT_TOKEN environment variable first (from BotFather).")

# Telegram repeats this value in a header, so nobody else can post fake updates.
SECRET = hashlib.sha256(BOT_TOKEN.encode()).hexdigest()

telegram_app = Application.builder().token(BOT_TOKEN).updater(None).build()


async def start(update, context):
    await update.message.reply_text(WELCOME)


async def handle_message(update, context):
    await update.message.reply_text(respond(update.message.text))


telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))


@asynccontextmanager
async def lifespan(app):
    await telegram_app.initialize()
    if PUBLIC_URL:
        await telegram_app.bot.set_webhook(PUBLIC_URL.rstrip("/") + "/webhook", secret_token=SECRET)
        print("Webhook set to", PUBLIC_URL.rstrip("/") + "/webhook")
    yield
    await telegram_app.shutdown()


app = FastAPI(title="Telegram-Render", lifespan=lifespan)


@app.post("/webhook")
async def webhook(request: Request):
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != SECRET:
        raise HTTPException(status_code=403)
    await telegram_app.process_update(Update.de_json(await request.json(), telegram_app.bot))
    return {"ok": True}


@app.api_route("/", methods=["GET", "HEAD"])
async def home():
    return {"status": "Telegram-Render bot is running"}
