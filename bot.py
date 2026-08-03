import logging
import os
from html import escape

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, ApplicationBuilder, CallbackQueryHandler, CommandHandler, ContextTypes

from config import (
    AI_ACCOUNTS,
    BOT_NAME,
    CHANNEL_USERNAME,
    PARTNERSHIP_TEXT,
    PAYMENT_CARD_NUMBER,
    PAYMENT_GATEWAY_URL,
    PAYMENT_RECEIPT_TEXT,
    REFERRAL_REWARD_TEXT,
    RULES_TEXT,
    SUPPORT_USERNAME,
    TEST_ACCOUNT_TEXT,
    VPN_SERVICES,
)

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
LOGGER = logging.getLogger(__name__)


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🛒 خرید فیلترشکن", callback_data="vpn")],
            [InlineKeyboardButton("🤖 خرید اکانت هوش مصنوعی", callback_data="ai_accounts")],
            [InlineKeyboardButton("💳 پرداخت و ارسال رسید", callback_data="payment")],
            [InlineKeyboardButton("👥 زیرمجموعه‌گیری", callback_data="referral")],
            [InlineKeyboardButton("🎁 اکانت تست", callback_data="test_account")],
            [InlineKeyboardButton("🤝 همکاری با ما", callback_data="partnership")],
            [InlineKeyboardButton("📦 سفارش‌های من", callback_data="orders")],
            [InlineKeyboardButton("📜 قوانین و راهنما", callback_data="rules")],
            [InlineKeyboardButton("💬 پشتیبانی", callback_data="support")],
        ]
    )


def back_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ بازگشت به منو", callback_data="home")]])


def vpn_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🌱 سرویس اکو", callback_data="vpn_eco")],
            [InlineKeyboardButton("⚡ سرویس اولترا", callback_data="vpn_ultra")],
            [InlineKeyboardButton("⬅️ بازگشت به منو", callback_data="home")],
        ]
    )


def format_vpn_plan(service_key: str) -> str:
    service = VPN_SERVICES[service_key]
    lines = [f"<b>سرویس {escape(service['title'])}</b>", escape(service["subtitle"]), ""]
    for index, plan in enumerate(service["plans"], start=1):
        lines.append(
            f"{index}. {escape(plan['name'])} | {escape(plan['traffic'])} | <b>{escape(plan['price'])}</b>"
        )
    lines.extend(["", "برای تکمیل خرید وارد بخش «پرداخت و ارسال رسید» شوید."])
    return "\n".join(lines)


def format_ai_accounts() -> str:
    lines = ["<b>🤖 اکانت‌های هوش مصنوعی</b>", ""]
    for index, account in enumerate(AI_ACCOUNTS, start=1):
        lines.append(
            f"{index}. {escape(account['name'])} | {escape(account['duration'])} | <b>{escape(account['price'])}</b>"
        )
    lines.extend(["", "برای تکمیل خرید وارد بخش «پرداخت و ارسال رسید» شوید."])
    return "\n".join(lines)


def format_payment_message() -> str:
    return "\n".join(
        [
            "<b>💳 پرداخت و ارسال رسید</b>",
            "",
            f"لینک درگاه پرداخت: {escape(PAYMENT_GATEWAY_URL)}",
            f"شماره کارت جایگزین: <code>{escape(PAYMENT_CARD_NUMBER)}</code>",
            "",
            escape(PAYMENT_RECEIPT_TEXT),
            f"پشتیبانی: {escape(SUPPORT_USERNAME)}",
        ]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    referral_code = context.args[0] if context.args else None
    text = f"سلام 👋\nبه <b>{escape(BOT_NAME)}</b> خوش آمدید.\nاز منوی زیر بخش مورد نظر را انتخاب کنید."
    if referral_code:
        text += f"\n\nکد معرف شما ثبت شد: <code>{escape(referral_code)}</code>"
    await update.message.reply_html(text, reply_markup=main_menu())


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "home":
        await query.edit_message_text(
            f"<b>{escape(BOT_NAME)}</b>\nاز منوی زیر بخش مورد نظر را انتخاب کنید.",
            parse_mode="HTML",
            reply_markup=main_menu(),
        )
    elif data == "vpn":
        await query.edit_message_text("یکی از سرویس‌های فیلترشکن را انتخاب کنید:", reply_markup=vpn_menu())
    elif data in {"vpn_eco", "vpn_ultra"}:
        await query.edit_message_text(
            format_vpn_plan(data.removeprefix("vpn_")), parse_mode="HTML", reply_markup=back_menu()
        )
    elif data == "ai_accounts":
        await query.edit_message_text(format_ai_accounts(), parse_mode="HTML", reply_markup=back_menu())
    elif data == "payment":
        await query.edit_message_text(
            format_payment_message(), parse_mode="HTML", reply_markup=back_menu()
        )
    elif data == "referral":
        user_id = query.from_user.id
        bot_username = (await context.bot.get_me()).username
        link = f"https://t.me/{bot_username}?start=ref_{user_id}"
        await query.edit_message_text(
            f"<b>👥 زیرمجموعه‌گیری</b>\n{escape(REFERRAL_REWARD_TEXT)}\n\nلینک اختصاصی شما:\n<code>{escape(link)}</code>",
            parse_mode="HTML",
            reply_markup=back_menu(),
        )
    elif data == "test_account":
        await query.edit_message_text(f"<b>🎁 اکانت تست</b>\n{escape(TEST_ACCOUNT_TEXT)}", parse_mode="HTML", reply_markup=back_menu())
    elif data == "partnership":
        await query.edit_message_text(f"<b>🤝 همکاری با ما</b>\n{escape(PARTNERSHIP_TEXT)}", parse_mode="HTML", reply_markup=back_menu())
    elif data == "orders":
        await query.edit_message_text("<b>📦 سفارش‌های من</b>\nدر نسخه فعلی، پیگیری سفارش از طریق پشتیبانی انجام می‌شود.", parse_mode="HTML", reply_markup=back_menu())
    elif data == "rules":
        await query.edit_message_text(f"<b>📜 قوانین و راهنما</b>\n{escape(RULES_TEXT)}", parse_mode="HTML", reply_markup=back_menu())
    elif data == "support":
        await query.edit_message_text(
            f"<b>💬 پشتیبانی</b>\nپشتیبانی: {escape(SUPPORT_USERNAME)}\nکانال اطلاع‌رسانی: {escape(CHANNEL_USERNAME)}",
            parse_mode="HTML",
            reply_markup=back_menu(),
        )


def build_application() -> Application:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN environment variable is required")

    application = ApplicationBuilder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_callback))
    return application


def run() -> None:
    application = build_application()
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    run()
