"""Agrégateur d'information — point d'entrée.

Usage :
    python aggregator.py            # collecte PUIS envoie le résumé
    python aggregator.py --collect  # collecte seulement (à lancer plusieurs fois/jour)
    python aggregator.py --send     # envoie le résumé des infos non encore envoyées
"""
import argparse
import yaml

import storage
import collectors
import digest
import notify


def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_collect(cfg, db):
    storage.init_db(db)
    items = collectors.collect_all(cfg["sources"], cfg.get("keywords"))
    new = sum(storage.add_item(it, db) for it in items)
    print(f"[collecte] {new} nouvelles infos sur {len(items)} récupérées")


def run_send(cfg, db):
    storage.init_db(db)
    items = storage.get_unsent(db)
    if not items:
        print("[envoi] rien à envoyer")
        return

    subject = cfg.get("subject", "Résumé quotidien")
    text = digest.build_text(items)
    html_body = digest.build_html(items)

    if cfg.get("email", {}).get("enabled"):
        notify.send_email(subject, text, html_body, cfg["email"])
        print(f"[envoi] email envoyé ({len(items)} infos)")

    if cfg.get("sms", {}).get("enabled"):
        notify.send_sms(digest.build_sms_summary(items), cfg["sms"])
        print("[envoi] SMS envoyé")

    storage.mark_sent([it["uid"] for it in items], db)


def main():
    parser = argparse.ArgumentParser(description="Agrégateur d'information")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--collect", action="store_true", help="collecter seulement")
    parser.add_argument("--send", action="store_true", help="envoyer le résumé seulement")
    args = parser.parse_args()

    cfg = load_config(args.config)
    db = cfg.get("database", "aggregator.db")

    do_both = not (args.collect or args.send)
    if args.collect or do_both:
        run_collect(cfg, db)
    if args.send or do_both:
        run_send(cfg, db)


if __name__ == "__main__":
    main()
