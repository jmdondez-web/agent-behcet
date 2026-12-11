# Agent santé Behçet

Veille hebdomadaire automatisée sur la recherche consacrée à la maladie de Behçet, à usage strictement personnel. Basé sur le pattern du mentor IA (Formation-ia).

## Périmètre
- Collecte : flux RSS PubMed (requêtes par catégorie : traitements, essais cliniques, recommandations, biomarqueurs).
- Synthèse : bref hebdomadaire en français via l'API Mistral, livraison Telegram, archivage en base.
- Q&A : interrogation de la base locale, réponses contraintes aux abstracts collectés, sources PMID citées.
- Limites : aucun conseil médical, aucune donnée de santé stockée, aucune invention.

## Structure
- `config.py` — requêtes PubMed, prompts, modèle.
- `collecte.py` — agrégation RSS → SQLite (`behcet.db`), dédoublonnage par PMID.
- `synthese.py` — bref hebdomadaire + envoi Telegram + archivage.
- `qa.py` — question-réponse sourcé (recherche mots-clés + Mistral).
- `bot_qa.py` — bot Telegram : `/veille` relit le dernier bref, tout autre texte déclenche le Q&A.
- `notification.py` — envoi Telegram (adapté du mentor IA).
- `deploy/` — unités systemd : bot Q&A + timer hebdo (lundi 07:00, rattrapage si serveur éteint).

## Installation (LXC Debian 12)
```bash
apt install -y python3-venv git
git clone https://github.com/jmdondez-web/agent-behcet.git /opt/agent-behcet
cd /opt/agent-behcet
python3 -m venv venv && venv/bin/pip install -r requirements.txt
cp env.example .env   # renseigner MISTRAL_API_KEY, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID
systemctl enable --now deploy/agent-behcet.service
systemctl enable --now deploy/veille-behcet.timer
```

## Test manuel
```bash
venv/bin/python collecte.py
venv/bin/python synthese.py
```

## Rappel RGPD
La base ne contient que des publications publiques (PubMed). Aucune donnée de santé personnelle n'entre dans le système, ni dans le repo, ni dans la base.
