from __future__ import annotations

import logging
import os
from datetime import datetime
from typing import Final

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ConversationHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from bot.storage import Storage

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

ASK_ADDRESS: Final[int] = 1
ASK_AMOUNT: Final[int] = 2
ASK_TX_HASH: Final[int] = 3

PRICE_MESSAGE = (
    "📌 TRX 能量購買價格\n"
    "- 1000 能量：10 TRX\n"
    "- 5000 能量：45 TRX\n"
    "- 10000 能量：80 TRX\n"
    "\n"
    "手續費：每筆 2%（最低 1 TRX）\n"
    "如需大量或客製方案請直接說明需求。"
)

START_MESSAGE = (
    "你好！這裡是 TRX 能量對換服務機器人。\n\n"
    "✅ 我們提供快速能量租借與訂單狀態追蹤。\n"
    "⚠️ 請確認你的錢包地址正確，並了解加密貨幣交易具有風險。\n\n"
    "下一步請使用 /price 查看價格，或輸入 /order 建立訂單。"
)

HELP_MESSAGE = (
    "可用指令：\n"
    "/start - 服務說明\n"
    "/price - 價格查詢\n"
    "/order - 建立訂單\n"
    "/help - 指令列表"
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(START_MESSAGE)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_MESSAGE)


async def price(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(PRICE_MESSAGE)


async def order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    storage = Storage()
    storage.load()
    storage.update_user_state(update.effective_user.id, "awaiting_address")
    await update.message.reply_text("請輸入你的 TRX 錢包地址：")
    return ASK_ADDRESS


def _is_valid_trx_address(text: str) -> bool:
    return text.startswith("T") and 34 <= len(text) <= 36


async def collect_address(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    address = update.message.text.strip()
    if not _is_valid_trx_address(address):
        await update.message.reply_text(
            "錢包地址格式似乎不正確，請確認後重新輸入（T 開頭）。"
        )
        return ASK_ADDRESS
    context.user_data["address"] = address
    storage = Storage()
    storage.load()
    storage.update_user_state(update.effective_user.id, "awaiting_amount")
    await update.message.reply_text("請輸入需要的能量數量，例如 1000：")
    return ASK_AMOUNT


async def collect_amount(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    if not text.isdigit() or int(text) <= 0:
        await update.message.reply_text("請輸入正整數的能量數量，例如 1000。")
        return ASK_AMOUNT
    context.user_data["amount"] = int(text)
    storage = Storage()
    storage.load()
    storage.update_user_state(update.effective_user.id, "awaiting_tx_hash")
    await update.message.reply_text("請輸入交易哈希（Tx Hash）：")
    return ASK_TX_HASH


async def collect_tx_hash(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    tx_hash = update.message.text.strip()
    if len(tx_hash) < 20:
        await update.message.reply_text(
            "交易哈希長度不足，請確認完整後重新輸入。"
        )
        return ASK_TX_HASH
    storage = Storage()
    storage.load()
    order_payload = {
        "user_id": update.effective_user.id,
        "username": update.effective_user.username,
        "address": context.user_data.get("address"),
        "amount": context.user_data.get("amount"),
        "tx_hash": tx_hash,
        "status": "pending_confirmation",
        "created_at": datetime.utcnow().isoformat(),
    }
    storage.add_order(order_payload)
    storage.update_user_state(update.effective_user.id, "submitted")
    await update.message.reply_text(
        "已收到訂單，正在查驗交易。\n"
        "狀態：等待確認 ✅\n"
        "若 10 分鐘內未更新，可再次聯絡客服。"
    )
    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("已取消訂單流程，如需重新開始請輸入 /order。")
    context.user_data.clear()
    return ConversationHandler.END


async def fallback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "抱歉，我沒有理解你的訊息。請使用 /help 查看指令。"
    )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Unexpected error", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(
            "系統發生錯誤，請稍後再試或輸入 /help。"
        )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN environment variable")

    application = (
        ApplicationBuilder()
        .token(token)
        .build()
    )

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("order", order)],
        states={
            ASK_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, collect_address)],
            ASK_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, collect_amount)],
            ASK_TX_HASH: [MessageHandler(filters.TEXT & ~filters.COMMAND, collect_tx_hash)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("price", price))
    application.add_handler(conv_handler)
    application.add_handler(MessageHandler(filters.ALL, fallback))
    application.add_error_handler(error_handler)

    logger.info("Bot started with polling")
    application.run_polling()


if __name__ == "__main__":
    main()
