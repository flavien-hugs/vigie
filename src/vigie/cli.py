"""Point d'entrée CLI de l'agrégateur.

Usage :
    vigie --config config/cotedivoire.yaml            # collecte PUIS envoie
    vigie --config config/cotedivoire.yaml --collect  # collecte seulement
    vigie --config config/cotedivoire.yaml --send     # envoie seulement
"""

from __future__ import annotations

import argparse

from vigie.config import Config
from vigie.logging_setup import setup_logging
from vigie.pipeline import run_collect, run_send
from vigie.storage import Storage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vigie", description="Agrégateur d'information")
    parser.add_argument("--config", default="config/config.example.yaml")
    parser.add_argument("--collect", action="store_true", help="collecter seulement")
    parser.add_argument("--send", action="store_true", help="envoyer le résumé seulement")
    parser.add_argument("-v", "--verbose", action="store_true", help="logs détaillés")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    setup_logging(args.verbose)

    cfg = Config.load(args.config)
    storage = Storage(cfg.database)

    do_both = not (args.collect or args.send)
    if args.collect or do_both:
        run_collect(cfg, storage)
    if args.send or do_both:
        run_send(cfg, storage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
