import os

from flask import Flask, request
from telegram import Update
from telegram.ext import Application

from bot import build_application

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change-me")
WEBHOOK_PATH = f"/telegram/{WEBHOOK_SECRET}"

telegram_app: Application = build_application()
app = Flask(__name__)
_started = False
async def ensure_telegram_app_started() -> None:
    global _started
    if _started:
        return

    await telegram_app.initialize()
    await telegram_app.start()
    _started = True


@app.get("/")
def health_check() -> str:
    return "Bot is running. Set Telegram webhook to the private webhook path."


@app.post(WEBHOOK_PATH)
async def telegram_webhook() -> tuple[str, int]:
    await ensure_telegram_app_started()
    update = Update.de_json(request.get_json(force=True), telegram_app.bot)
    await telegram_app.process_update(update)
    return "ok", 200
