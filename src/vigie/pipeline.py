"""Orchestration : collecte et envoi, découplés via la base SQLite."""

from __future__ import annotations

from vigie import collectors, digest, notify
from vigie.classify import classify_all
from vigie.config import Config
from vigie.logging_setup import get_logger
from vigie.storage import Storage

log = get_logger(__name__)


def run_collect(cfg: Config, storage: Storage) -> int:
    """Collecte toutes les sources et stocke les nouveautés. Renvoie le nb de nouveautés."""
    items = collectors.collect_all(cfg.sources, cfg.keywords)
    classify_all(items, cfg.categories)  # catégorie source-fixe respectée, sinon auto
    new = storage.add_items(items)
    log.info("collecte : %d nouvelles infos sur %d récupérées", new, len(items))
    return new


def run_send(cfg: Config, storage: Storage) -> int:
    """Envoie le résumé des infos non encore envoyées. Renvoie le nb d'infos envoyées."""
    items = storage.get_unsent()
    if not items:
        log.info("envoi : rien à envoyer")
        return 0

    if cfg.email.enabled:
        notify.send_email(
            cfg.subject, digest.build_text(items), digest.build_html(items), cfg.email
        )
        log.info("email envoyé (%d infos)", len(items))

    if cfg.sms.enabled:
        notify.send_sms(digest.build_sms_summary(items), cfg.sms)
        log.info("SMS envoyé")

    storage.mark_sent([it.uid for it in items])
    return len(items)
