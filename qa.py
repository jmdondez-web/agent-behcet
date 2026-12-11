#!/usr/bin/env python3
# ============================================
# Agent santé Behçet — Q&A sourcé
# Recherche par mots-clés dans la base locale,
# puis réponse Mistral contrainte aux extraits.
# ============================================

import sqlite3

from mistralai import Mistral

from config import DB_PATH, MODELE_MISTRAL, PROMPT_QA


def _lire_env(cle):
    with open(".env") as f:
        for line in f:
            if line.startswith(cle + "="):
                return line.split("=", 1)[1].strip()
    raise SystemExit(f"{cle} absent du fichier .env")


def recherche(question, k=8):
    mots = [m for m in question.lower().replace(",", " ").replace("?", "").split() if len(m) > 3]
    if not mots:
        return []
    like = " OR ".join(["titre LIKE ? OR resume LIKE ?"] * len(mots))
    params = []
    for m in mots:
        params += [f"%{m}%", f"%{m}%"]
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        f"SELECT pmid, titre, resume, categorie FROM articles WHERE {like} LIMIT ?",
        (*params, k),
    ).fetchall()
    conn.close()
    return rows


def repond(question):
    rows = recherche(question)
    if not rows:
        return ("Je ne trouve rien dans la base locale sur ce sujet. "
                "Relance la collecte ou reformule (le contenu est limité aux abstracts PubMed collectés).")
    contexte = "\n\n".join(
        f"[{cat}] PMID {pmid} — {titre}\n{resume[:800]}"
        for pmid, titre, resume, cat in rows
    )
    client = Mistral(api_key=_lire_env("MISTRAL_API_KEY"))
    rep = client.chat.complete(
        model=MODELE_MISTRAL,
        messages=[{"role": "user", "content": PROMPT_QA.format(contexte=contexte) + "\n\nQuestion : " + question}],
        max_tokens=1500,
    )
    return rep.choices[0].message.content


if __name__ == "__main__":
    import sys
    print(repond(" ".join(sys.argv[1:])))
