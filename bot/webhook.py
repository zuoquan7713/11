from __future__ import annotations

import logging
import os

from telegram.ext import ApplicationBuilder

from bot.main import (
    ASK_ADDRESS,
    ASK_AMOUNT,
    ASK_TX_HASH,
    cancel,
    collect_address,
    collect_amount,
    collect_tx_hash,
    help_command,
    order,
    price,
    start,
)
from telegram.ext import CommandHandler, ConversationHandler, MessageHandler, filters

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    webhook_url = os.getenv("TELEGRAM_WEBHOOK_URL")
    listen = os.getenv("WEBHOOK_LISTEN", "0.0.0.0")
    port = int(os.getenv("WEBHOOK_PORT", "8080"))

    if not token or not webhook_url:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_WEBHOOK_URL")

    application = ApplicationBuilder().token(token).build()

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

    logger.info("Bot started with webhook")
    application.run_webhook(
        listen=listen,
        port=port,
        url_path=token,
        webhook_url=f"{webhook_url}/{token}",
    )


if __name__ == "__main__":
    main()
