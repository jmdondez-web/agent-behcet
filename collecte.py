#!/usr/bin/env python3
# ============================================
# Agent santé Behçet — collecte PubMed
# Récupère les flux RSS PubMed, dédoublonne,
# stocke les nouveaux articles dans SQLite.
# ============================================

import sqlite3
import time

import feedparser

from config import REQUETES, DB_PATH


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            pmid TEXT PRIMARY KEY,
            titre TEXT NOT NULL,
            lien TEXT NOT NULL,
            resume TEXT,
            categorie TEXT,
            date_pub TEXT,
            vu INTEGER DEFAULT 0,
            date_collecte TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS briefs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            contenu TEXT NOT NULL
        )
    """)
    conn.commit()


def url_rss(requete):
    return (
        "https://pubmed.ncbi.nlm.nih.gov/rss/search/"
        "?term=" + requete.replace(" ", "+") +
        "&limit=30&sort=date&format=rss"
    )


def collecte():
    nouveaux = 0
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    for requete, categorie in REQUETES:
        flux = feedparser.parse(url_rss(requete))
        for entry in flux.entries:
            pmid = entry.get("ncbi_pmid") or entry.get("id", "").split("/")[-1]
            if not pmid:
                continue
            cur = conn.execute(
                "INSERT OR IGNORE INTO articles (pmid, titre, lien, resume, categorie, date_pub, vu, date_collecte) VALUES (?,?,?,?,?,?,0,date('now'))",
                (pmid, entry.get("title", "").strip(), entry.get("link", ""),
                 entry.get("summary", ""), categorie, entry.get("published", "")),
            )
            nouveaux += cur.rowcount
        time.sleep(1)  # courtoisie API
    conn.commit()
    conn.close()
    return nouveaux


if __name__ == "__main__":
    print(f"{collecte()} nouveaux articles prêts pour la synthèse.")
