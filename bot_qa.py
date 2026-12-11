#!/usr/bin/env python3
# ============================================
# Agent santé Behçet — bot Telegram Q&A
# Adapté du bot_telegram.py du mentor IA.
# /veille -> dernier bref ; tout autre texte -> Q&A sourcé.
# ============================================

import logging
import sqlite3

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

import qa
from config import DB_PATH

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def _lire_env(cle):
    with open(".env") as f:
        for line in f:
            if line.startswith(cle + "="):
                return line.split("=", 1)[1].strip()
    raise SystemExit(f"{cle} absent du fichier .env")


async def cmd_veille(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT date, contenu FROM briefs ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    if not row:
        await update.message.reply_text("Aucun bref encore généré.")
        return
    for i in range(0, len(row[1]), 4000):
        await update.message.reply_text(row[1][i:i + 4000])


async def cmd_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = update.message.text.strip()
    if not question:
        return
    await update.message.chat.send_action("typing")
    try:
        reponse = qa.repond(question)
    except Exception as e:
        logger.exception(e)
        await update.message.reply_text("Erreur lors du traitement.")
        return
    for i in range(0, len(reponse), 4000):
        await update.message.reply_text(reponse[i:i + 4000])


def main():
    app = Application.builder().token(_lire_env("TELEGRAM_TOKEN")).build()
    app.add_handler(CommandHandler("veille", cmd_veille))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, cmd_question))
    app.run_polling()


if __name__ == "__main__":
    main()
