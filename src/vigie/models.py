"""Modèles de données partagés par toute la chaîne de traitement."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field


@dataclass(slots=True)
class Item:
    """Une information collectée, normalisée quelle que soit sa source."""

    source: str
    title: str
    url: str | None = None
    summary: str = ""
    published: str = ""
    category: str = ""  # rempli par le classifieur (voir vigie.classify)

    @property
    def uid(self) -> str:
        """Identifiant stable d'une info : sert à détecter les doublons."""
        basis = f"{self.url or ''}|{self.title or ''}|{self.source}"
        return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:16]

    def matches_keywords(self, keywords: list[str] | None) -> bool:
        """True si aucun filtre, ou si un mot-clé apparaît dans titre/résumé."""
        if not keywords:
            return True
        haystack = f"{self.title} {self.summary or ''}".lower()
        return any(k.lower() in haystack for k in keywords)


@dataclass(slots=True)
class StoredItem(Item):
    """Item tel que relu depuis la base (avec métadonnées de stockage)."""

    collected_at: str = ""
    sent: bool = False
    _uid: str = field(default="", repr=False)

    @property
    def uid(self) -> str:  # type: ignore[override]
        return self._uid or super().uid
