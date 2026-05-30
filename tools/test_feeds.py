"""Teste des URL de flux RSS candidates et indique lesquelles fonctionnent.

Usage :
    python test_feeds.py                 # teste la liste intégrée (les 8 sites)
    python test_feeds.py URL1 URL2 ...   # teste tes propres URL

Pour chaque site, dès qu'un flux renvoie des articles, on s'arrête et on
l'affiche au format prêt à coller dans config.yaml.
"""

import logging
import sys

try:
    import feedparser
except ImportError:
    sys.exit("Installe d'abord la dépendance :  pip install feedparser")

# Logs (progression du scan) -> stderr ; les blocs YAML à coller -> stdout (print).
logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stderr)
log = logging.getLogger("test_feeds")


# Hypothèses de flux par site (du plus probable au moins probable).
CANDIDATES = {
    "🗞️ L'Intelligent d'Abidjan": [
        "https://www.lintelligentdabidjan.info/news/feed/",
        "https://www.lintelligentdabidjan.info/feed/",
    ],
    "🗞️ Africtelegraph": [
        "https://africtelegraph.com/feed/",
    ],
    "🗞️ Koaci": [
        "https://www.koaci.com/rss",
        "https://www.koaci.com/feed/",
        "https://www.koaci.com/rss.xml",
    ],
    "🗞️ Connectionivoirienne": [
        "https://connectionivoirienne.net/feed/",
    ],
    "🗞️ Afrique-sur7": [
        "https://www.afrique-sur7.fr/feed/",
        "https://www.afrique-sur7.fr/cote-divoire/feed/",
    ],
    "🗞️ Fraternité Matin": [
        "https://www.fratmat.info/rss.xml",
        "https://www.fratmat.info/feed",
        "https://www.fratmat.info/index.php/feed",
    ],
    "🗞️ 7info": [
        "https://www.7info.ci/feed/",
    ],
    "🗞️ Linfodrome": [
        "https://www.linfodrome.com/feed",
        "https://www.linfodrome.com/rss.xml",
        "https://www.linfodrome.com/feed/",
    ],
}


def main():
    if len(sys.argv) > 1:
        groups = {"(URL perso)": sys.argv[1:]}
    else:
        groups = CANDIDATES

    working = []
    for name, urls in groups.items():
        log.info("\n=== %s ===", name)
        for url in urls:
            try:
                d = feedparser.parse(url)
                n = len(d.entries)
                if n > 0:
                    title = (d.feed.get("title", "") or "")[:45]
                    log.info("  ✅ %s  (%d articles — « %s »)", url, n, title)
                    working.append((name, url))
                    break  # un flux qui marche suffit pour ce site
                log.info("  ❌ %s  (0 article)", url)
            except Exception as e:
                log.warning("  ⚠️  %s  (%s)", url, e)

    log.info("\n%s", "=" * 60)
    if working:
        log.info("Flux fonctionnels — à coller dans la section 'sources:' :\n")
        for name, url in working:
            clean = name.replace("🗞️ ", "")
            print(f'  - name: "{clean}"')
            print("    type: rss")
            print(f'    url: "{url}"')
            print("    limit: 20\n")
    else:
        log.warning("Aucun flux RSS trouvé. Ces sites nécessitent du scraping (type: scrape).")


if __name__ == "__main__":
    main()
