#!/usr/bin/env python3
# ============================================
# Agent santé Behçet — notification Telegram
# Adapté du bot_telegram.py du mentor IA.
# ============================================

import requests


def _lire_env(cle):
    with open(".env") as f:
        for line in f:
            if line.startswith(cle + "="):
                return line.split("=", 1)[1].strip()
    raise SystemExit(f"{cle} absent du fichier .env")


def envoie_telegram(texte, max_len=4000):
    """Découpe et envoie le texte au chat Telegram configuré."""
    token = _lire_env("TELEGRAM_TOKEN")
    chat_id = _lire_env("TELEGRAM_CHAT_ID")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    for i in range(0, len(texte), max_len):
        chunk = texte[i:i + max_len]
        rep = requests.post(url, json={"chat_id": chat_id, "text": chunk}, timeout=30)
        rep.raise_for_status()
