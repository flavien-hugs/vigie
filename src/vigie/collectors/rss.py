"""Collecteur RSS/Atom via feedparser."""

from __future__ import annotations

import feedparser

from vigie.collectors.base import DEFAULT_LIMIT, register
from vigie.models import Item

# Cache des flux téléchargés pendant l'exécution courante : si plusieurs sources
# réutilisent le même flux (filtré différemment), on ne le télécharge qu'une fois.
_FEED_CACHE: dict[str, feedparser.FeedParserDict] = {}


def clear_cache() -> None:
    _FEED_CACHE.clear()


@register("rss")
def collect_rss(source: dict) -> list[Item]:
    name = source["name"]
    url = source["url"]
    if url not in _FEED_CACHE:
        _FEED_CACHE[url] = feedparser.parse(url)
    feed = _FEED_CACHE[url]
    return [
        Item(
            source=name,
            title=entry.get("title", "(sans titre)"),
            url=entry.get("link"),
            summary=(entry.get("summary", "") or "")[:500],
            published=entry.get("published", ""),
        )
        for entry in feed.entries[: source.get("limit", DEFAULT_LIMIT)]
    ]
