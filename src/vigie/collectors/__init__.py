"""Collecteurs de sources. Importer les modules enregistre leurs `type:` dans le registre."""

from __future__ import annotations

# Imports pour effet de bord : chaque module s'auto-enregistre via @register.
from vigie.collectors import api as _api  # noqa: F401
from vigie.collectors import rss as _rss  # noqa: F401
from vigie.collectors import scrape as _scrape  # noqa: F401
from vigie.collectors.base import get_collector
from vigie.collectors.rss import clear_cache
from vigie.logging_setup import get_logger
from vigie.models import Item

log = get_logger(__name__)

__all__ = ["collect_all", "get_collector"]


def collect_all(sources: list[dict], keywords: list[str] | None = None) -> list[Item]:
    """Parcourt toutes les sources, applique le filtre par mots-clés.

    Une source en erreur ne bloque pas les autres.
    """
    clear_cache()  # flux frais à chaque exécution
    collected: list[Item] = []
    for source in sources:
        collector = get_collector(source["type"])
        if collector is None:
            log.warning("type de source inconnu : %s", source["type"])
            continue
        try:
            items = collector(source)
        except Exception as exc:  # une source défaillante ne doit pas tout arrêter
            log.error("collecte échouée pour %s : %s", source.get("name"), exc)
            continue
        kw = source.get("keywords", keywords)
        items = [it for it in items if it.matches_keywords(kw)]
        # Catégorie déclarée sur la source (a priorité sur le classement auto).
        source_category = source.get("category", "")
        if source_category:
            for it in items:
                it.category = source_category
        collected.extend(items)
        log.info("%s : %d infos", source["name"], len(items))
    return collected
