#!/usr/bin/env python3
# ============================================
# Agent santé Behçet — synthèse hebdomadaire
# Prend les articles non encore traités,
# génère le bref via l'API Mistral, l'archive
# et l'envoie via Telegram.
# ============================================

import sqlite3

from mistralai import Mistral

from config import DB_PATH, MODELE_MISTRAL, PROMPT_SYNTHESE
from notification import envoie_telegram


def _lire_env(cle):
    with open(".env") as f:
        for line in f:
            if line.startswith(cle + "="):
                return line.split("=", 1)[1].strip()
    raise SystemExit(f"{cle} absent du fichier .env")


def charge_nouveaux(limite=40):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT pmid, titre, resume, categorie FROM articles WHERE vu = 0 ORDER BY date_pub DESC LIMIT ?",
        (limite,),
    ).fetchall()
    conn.close()
    return rows


def marque_vus():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE articles SET vu = 1 WHERE vu = 0")
    conn.commit()
    conn.close()


def archive_bref(contenu):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT INTO briefs (date, contenu) VALUES (date('now'), ?)", (contenu,))
    conn.commit()
    conn.close()


def generee_bref():
    rows = charge_nouveaux()
    if not rows:
        return "Rien de nouveau cette semaine — aucun article PubMed non traité."
    articles = "\n\n".join(
        f"[{cat}] PMID {pmid} — {titre}\n{resume[:1200]}"
        for pmid, titre, resume, cat in rows
    )
    client = Mistral(api_key=_lire_env("MISTRAL_API_KEY"))
    rep = client.chat.complete(
        model=MODELE_MISTRAL,
        messages=[{"role": "user", "content": PROMPT_SYNTHESE.format(articles=articles)}],
        max_tokens=2000,
    )
    bref = rep.choices[0].message.content
    archive_bref(bref)
    marque_vus()
    return bref


if __name__ == "__main__":
    bref = generee_bref()
    envoie_telegram(bref)
    print("Bref généré et envoyé.")
