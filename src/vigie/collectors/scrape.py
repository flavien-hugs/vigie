"""Collecteur par scraping HTML via sélecteurs CSS."""

from __future__ import annotations

from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from vigie.collectors.base import DEFAULT_LIMIT, HTTP_TIMEOUT, USER_AGENT, register
from vigie.models import Item


@register("scrape")
def collect_scrape(source: dict) -> list[Item]:
    """'selectors' = {item, title, link} ; les liens relatifs sont absolutisés."""
    name = source["name"]
    resp = requests.get(source["url"], headers={"User-Agent": USER_AGENT}, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    sel = source["selectors"]

    items: list[Item] = []
    for node in soup.select(sel["item"])[: source.get("limit", DEFAULT_LIMIT)]:
        title_node = node.select_one(sel["title"]) if sel.get("title") else node
        link_node = node.select_one(sel["link"]) if sel.get("link") else None
        if link_node is None:
            link_node = node.find("a", href=True)  # repli : 1er lien du bloc

        title = title_node.get_text(strip=True) if title_node else "(sans titre)"
        href = link_node.get("href") if link_node else None
        url = urljoin(source["url"], href) if href else None  # relatif -> absolu

        if title and title != "(sans titre)":
            items.append(Item(source=name, title=title, url=url))
    return items
