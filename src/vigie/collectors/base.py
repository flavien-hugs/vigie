"""Socle commun des collecteurs : protocole, registre et exécution tolérante aux pannes."""

from __future__ import annotations

from collections.abc import Callable

from vigie.logging_setup import get_logger
from vigie.models import Item

log = get_logger(__name__)

USER_AGENT = "Mozilla/5.0 (info-aggregator)"
DEFAULT_LIMIT = 20
HTTP_TIMEOUT = 20

# Un collecteur prend la config d'une source (dict) et renvoie une liste d'Item.
Collector = Callable[[dict], list[Item]]

_REGISTRY: dict[str, Collector] = {}


def register(source_type: str) -> Callable[[Collector], Collector]:
    """Décorateur enregistrant une fonction comme collecteur d'un `type:` donné."""

    def decorator(func: Collector) -> Collector:
        _REGISTRY[source_type] = func
        return func

    return decorator


def get_collector(source_type: str) -> Collector | None:
    return _REGISTRY.get(source_type)
