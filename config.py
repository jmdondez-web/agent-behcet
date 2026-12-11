#!/usr/bin/env python3
# ============================================
# Agent santé Behçet — configuration
# ============================================

# Base SQLite locale
DB_PATH = "behcet.db"

# Requêtes PubMed (terme, catégorie du brief)
REQUETES = [
    ('Behcet syndrome treatment', 'traitements'),
    ('Behcet syndrome clinical trial', 'essais cliniques'),
    ('Behcet syndrome guidelines OR recommendations', 'recommandations'),
    ('Behcet syndrome biomarker OR pathogenesis', 'biomarqueurs'),
]

# Modèle Mistral (même version que le mentor IA)
MODELE_MISTRAL = "mistral-small-latest"

PROMPT_SYNTHESE = """Tu es un assistant de veille médicale personnel. Voici des abstracts PubMed récents sur la maladie de Behçet, classés par catégorie.

{articles}

Rédige un bref en français, structuré ainsi :
1. Nouveautés par catégorie (traitements, essais, recommandations, biomarqueurs) — uniquement ce qui est réellement nouveau.
2. Points à retenir (2-3 phrases max).
3. "Rien de notable cette semaine" si c'est le cas — ne t'invente rien, ne gonfle pas le contenu.

Règles : vulgarise, cite le PMID entre parenthèses après chaque point, aucune recommandation thérapeutique personnelle, aucune donnée inventée."""

PROMPT_QA = """Tu es un assistant de veille médicale personnel sur la maladie de Behçet. Réponds en français à la question de l'utilisateur en te basant STRICTEMENT sur les extraits d'abstracts PubMed fournis. Cite les PMID utilisés. Si les extraits ne contiennent pas la réponse, dis-le clairement. Aucun conseil médical personnalisé : renvoie vers le médecin traitant pour toute décision.

Extraits :
{contexte}
"""
