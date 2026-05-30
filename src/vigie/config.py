"""Chargement et validation de la configuration YAML.

Transforme le YAML en objets typés plutôt que de balader des dict partout :
les erreurs de config sont détectées au démarrage, pas en plein run.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass(slots=True)
class EmailConfig:
    enabled: bool = False
    smtp_host: str = ""
    smtp_port: int = 587
    sender: str = ""
    to: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict | None) -> EmailConfig:
        d = d or {}
        return cls(
            enabled=bool(d.get("enabled", False)),
            smtp_host=d.get("smtp_host", ""),
            smtp_port=int(d.get("smtp_port", 587)),
            sender=d.get("from", ""),
            to=list(d.get("to", [])),
        )


@dataclass(slots=True)
class SmsConfig:
    enabled: bool = False
    sender: str = ""
    to: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict | None) -> SmsConfig:
        d = d or {}
        return cls(
            enabled=bool(d.get("enabled", False)),
            sender=d.get("from", ""),
            to=list(d.get("to", [])),
        )


@dataclass(slots=True)
class Config:
    database: str = "data.db"
    subject: str = "Résumé quotidien"
    keywords: list[str] = field(default_factory=list)
    # Taxonomie {catégorie: [mots-clés]} pour le classement auto (ordre = priorité).
    categories: dict[str, list[str]] = field(default_factory=dict)
    sources: list[dict] = field(default_factory=list)
    email: EmailConfig = field(default_factory=EmailConfig)
    sms: SmsConfig = field(default_factory=SmsConfig)

    @classmethod
    def load(cls, path: str | Path) -> Config:
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Fichier de configuration introuvable : {path}")
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

        sources = raw.get("sources") or []
        for i, src in enumerate(sources):
            if "name" not in src or "type" not in src:
                raise ValueError(f"Source #{i + 1} invalide : 'name' et 'type' sont requis")

        return cls(
            database=raw.get("database", "data.db"),
            subject=raw.get("subject", "Résumé quotidien"),
            keywords=list(raw.get("keywords") or []),
            categories={k: list(v or []) for k, v in (raw.get("categories") or {}).items()},
            sources=sources,
            email=EmailConfig.from_dict(raw.get("email")),
            sms=SmsConfig.from_dict(raw.get("sms")),
        )
