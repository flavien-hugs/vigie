"""Collecteurs : RSS, API JSON, scraping HTML.
Dépendances : feedparser, requests, beautifulsoup4."""
from urllib.parse import urljoin

import feedparser
import requests
from bs4 import BeautifulSoup

UA = {"User-Agent": "Mozilla/5.0 (info-aggregator)"}

# Cache des flux déjà téléchargés pendant l'exécution courante : si plusieurs
# sources réutilisent le même flux (filtré différemment), on ne télécharge
# qu'une seule fois. Vidé au début de chaque collecte (voir collect_all).
_FEED_CACHE = {}


def collect_rss(source):
    name = source["name"]
    url = source["url"]
    if url not in _FEED_CACHE:
        _FEED_CACHE[url] = feedparser.parse(url)
    feed = _FEED_CACHE[url]
    items = []
    for entry in feed.entries[: source.get("limit", 20)]:
        items.append(
            {
                "source": name,
                "title": entry.get("title", "(sans titre)"),
                "url": entry.get("link"),
                "summary": (entry.get("summary", "") or "")[:500],
                "published": entry.get("published", ""),
            }
        )
    return items


def _dig(data, path):
    """Suit un chemin pointé dans un objet JSON, ex: 'data.articles.0.title'."""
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


def collect_api(source):
    """API JSON générique. 'items_path' pointe vers la liste, 'fields' mappe les champs.
    Pour une API exotique, il est souvent plus simple d'écrire une fonction dédiée."""
    name = source["name"]
    resp = requests.get(
        source["url"],
        headers=source.get("headers", {}),
        params=source.get("params", {}),
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    records = _dig(data, source.get("items_path", "")) if source.get("items_path") else data
    if not isinstance(records, list):
        records = [records]
    fields = source.get("fields", {})
    items = []
    for rec in records[: source.get("limit", 20)]:
        items.append(
            {
                "source": name,
                "title": str(_dig(rec, fields.get("title", "title")) or "(sans titre)"),
                "url": _dig(rec, fields.get("url", "url")),
                "summary": str(_dig(rec, fields.get("summary", "")) or "")[:500],
                "published": str(_dig(rec, fields.get("published", "")) or ""),
            }
        )
    return items


def collect_scrape(source):
    """Scraping via sélecteurs CSS. 'selectors' = {item, title, link}."""
    name = source["name"]
    resp = requests.get(source["url"], headers=UA, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    sel = source["selectors"]
    items = []
    for node in soup.select(sel["item"])[: source.get("limit", 20)]:
        title_node = node.select_one(sel["title"]) if sel.get("title") else node
        link_node = node.select_one(sel["link"]) if sel.get("link") else None
        if link_node is None:
            link_node = node.find("a", href=True)  # repli : 1er lien du bloc

        title = title_node.get_text(strip=True) if title_node else "(sans titre)"
        href = link_node.get("href") if link_node else None
        # liens relatifs -> absolus (sinon liens cassés dans le résumé)
        url = urljoin(source["url"], href) if href else None

        if title and title != "(sans titre)":
            items.append(
                {"source": name, "title": title, "url": url, "summary": "", "published": ""}
            )
    return items


COLLECTORS = {"rss": collect_rss, "api": collect_api, "scrape": collect_scrape}


def matches_keywords(item, keywords):
    if not keywords:
        return True
    haystack = f"{item['title']} {item.get('summary') or ''}".lower()
    return any(k.lower() in haystack for k in keywords)


def collect_all(sources, keywords=None):
    """Parcourt toutes les sources, applique le filtre par mots-clés.
    Une source en erreur ne bloque pas les autres."""
    _FEED_CACHE.clear()  # flux frais à chaque exécution
    collected = []
    for source in sources:
        collector = COLLECTORS.get(source["type"])
        if not collector:
            print(f"[attention] type inconnu : {source['type']}")
            continue
        try:
            items = collector(source)
        except Exception as e:
            print(f"[erreur] {source.get('name')} : {e}")
            continue
        kw = source.get("keywords", keywords)
        items = [it for it in items if matches_keywords(it, kw)]
        collected.extend(items)
        print(f"[ok] {source['name']} : {len(items)} infos")
    return collected
