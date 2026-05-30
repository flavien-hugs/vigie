"""Aide au scraping : télécharge une page et propose les sélecteurs CSS.

Usage :
    python inspect_page.py https://www.koaci.com/

Repère les blocs répétés contenant un lien + un titre (= les articles d'une
liste), affiche leur sélecteur 'item', puis un aperçu des titres/liens.
Recopie le sélecteur proposé dans config.yaml, vérifie l'aperçu, ajuste.
"""

import logging
import sys
from collections import Counter
from urllib.parse import urljoin

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    sys.exit("Installe d'abord :  pip install requests beautifulsoup4")

# Logs (exploration de la page) -> stderr ; le bloc YAML à coller -> stdout (print).
logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stderr)
log = logging.getLogger("inspect_page")

UA = {"User-Agent": "Mozilla/5.0 (selector-inspector)"}


def selector_for(tag):
    """Sélecteur lisible : on se base sur la 1re classe (signal d'un bloc répété)."""
    classes = tag.get("class") or []
    return f"{tag.name}.{classes[0]}" if classes else tag.name


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage : python inspect_page.py <URL>")
    url = sys.argv[1]

    try:
        html = requests.get(url, headers=UA, timeout=20).text
    except Exception as e:
        sys.exit(f"Impossible de charger la page : {e}")
    soup = BeautifulSoup(html, "html.parser")

    # 1) Compter les blocs "article plausible" : contiennent un lien ET un titre.
    counter = Counter()
    example = {}
    for tag in soup.find_all(["article", "div", "li"]):
        a = tag.find("a", href=True)
        h = tag.find(["h1", "h2", "h3", "h4"])
        if a and (h or a.get_text(strip=True)):
            sel = selector_for(tag)
            counter[sel] += 1
            example.setdefault(sel, tag)

    top = [(s, c) for s, c in counter.most_common(15) if c >= 3] or counter.most_common(8)

    log.info("\nBlocs répétés les plus probables sur %s :\n", url)
    if not top:
        log.warning("  (rien de net — la page est peut-être rendue en JavaScript ;")
        log.warning("   dans ce cas, scraping classique impossible, voir RSS.app)")
        return
    for sel, count in top:
        log.info('  %3d×  item: "%s"', count, sel)

    # 2) Aperçu avec le meilleur candidat.
    best_sel, _ = top[0]
    name = best_sel.split(".")[0]
    first_class = best_sel.split(".")[1] if "." in best_sel else None

    def match(t):
        return t.name == name and (first_class is None or first_class in (t.get("class") or []))

    nodes = [t for t in soup.find_all(name) if match(t)][:6]
    log.info('\nAperçu avec item = "%s" :\n', best_sel)
    for node in nodes:
        h = node.find(["h1", "h2", "h3", "h4"])
        a = node.find("a", href=True)
        title = (h.get_text(strip=True) if h else (a.get_text(strip=True) if a else ""))[:70]
        link = urljoin(url, a["href"]) if a else ""
        log.info("  • %s", title)
        log.info("    %s", link)

    # 3) Suggestion prête à coller.
    h = example[best_sel].find(["h1", "h2", "h3", "h4"])
    title_sel = h.name if h else "a"
    log.info("\n--- À coller dans config.yaml ---")
    print('  - name: "À nommer"')
    print("    type: scrape")
    print(f'    url: "{url}"')
    print("    selectors:")
    print(f'      item: "{best_sel}"')
    print(f'      title: "{title_sel}"')
    print('      link: "a"')
    print("    limit: 20")


if __name__ == "__main__":
    main()
