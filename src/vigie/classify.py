"""Classement des informations en catégories (approche hybride).

Règle :
1. Si la source a déclaré une `category:`, l'Item la porte déjà → on la respecte.
2. Sinon, on cherche la première catégorie de la taxonomie dont un mot-clé
   apparaît dans le titre/résumé.
3. À défaut, l'Item tombe dans la catégorie par défaut « Divers ».
"""

from __future__ import annotations

from vigie.models import Item

DEFAULT_CATEGORY = "Divers"

# La taxonomie est un dict ordonné {catégorie: [mots-clés]}.
# L'ordre compte : la première catégorie qui matche gagne.
Taxonomy = dict[str, list[str]]


def classify(item: Item, taxonomy: Taxonomy) -> str:
    """Renvoie la catégorie d'un Item (sans le modifier)."""
    if item.category:  # imposée par la source
        return item.category
    haystack = f"{item.title} {item.summary or ''}".lower()
    for category, keywords in taxonomy.items():
        if any(kw.lower() in haystack for kw in keywords):
            return category
    return DEFAULT_CATEGORY


def classify_all(items: list[Item], taxonomy: Taxonomy) -> None:
    """Affecte sur place la catégorie de chaque Item."""
    for item in items:
        item.category = classify(item, taxonomy)
