"""Collecteur API JSON générique (mapping de champs par chemins pointés)."""

from __future__ import annotations

from typing import Any

import requests

from vigie.collectors.base import DEFAULT_LIMIT, HTTP_TIMEOUT, register
from vigie.models import Item


def dig(data: Any, path: str | None) -> Any:
    """Suit un chemin pointé dans un objet JSON, ex : 'data.articles.0.title'."""
    cur = data
    for key in (path or "").split("."):
        if key == "":
            continue
        if isinstance(cur, list):
            cur = cur[int(key)]
        elif isinstance(cur, dict):
            cur = cur.get(key)
        else:
            return None
        if cur is None:
            return None
    return cur


@register("api")
def collect_api(source: dict) -> list[Item]:
    """'items_path' pointe vers la liste, 'fields' mappe les champs.

    Pour une API à la structure exotique, écrire une fonction dédiée est souvent
    plus clair que ce mapping générique.
    """
    name = source["name"]
    resp = requests.get(
        source["url"],
        headers=source.get("headers", {}),
        params=source.get("params", {}),
        timeout=HTTP_TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    records = dig(data, source.get("items_path", "")) if source.get("items_path") else data
    if not isinstance(records, list):
        records = [records]
    fields = source.get("fields", {})
    return [
        Item(
            source=name,
            title=str(dig(rec, fields.get("title", "title")) or "(sans titre)"),
            url=dig(rec, fields.get("url", "url")),
            summary=str(dig(rec, fields.get("summary", "")) or "")[:500],
            published=str(dig(rec, fields.get("published", "")) or ""),
        )
        for rec in records[: source.get("limit", DEFAULT_LIMIT)]
    ]
