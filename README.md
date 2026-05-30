# Vigie — Agrégateur d'information (Côte d'Ivoire)

Collecte l'actualité depuis des flux **RSS**, des **API JSON** et par **scraping**,
déduplique, puis envoie chaque jour un **résumé thématique** par email (et SMS optionnel).
Pré-configuré pour la veille ivoirienne: business, agriculture, plan de développement,
éducation, santé, politique, économie, bien-être, et un **radar « emploi caché »**.

## Architecture

Layout `src/`, package `vigie` installable, collecte et envoi **découplés** via SQLite.

```
Sources (RSS / API / scrape) ─► collectors/ ─► Item ─► storage (SQLite, dédup)
                                                              │
                                                              ▼
            notify (email / SMS) ◄─ digest (HTML / texte / SMS) ◄─ pipeline
                                                              ▲
                                                       cli (point d'entrée)
```

```
src/vigie/
├── cli.py              point d'entrée CLI (commande `vigie`)
├── pipeline.py         orchestration collecte / envoi
├── config.py           chargement + validation de la config YAML (typée)
├── classify.py         classement hybride en catégories (source-fixe / auto)
├── models.py           Item / StoredItem (dédup, filtrage par mots-clés)
├── storage.py          base SQLite, déduplication, suivi des envois
├── digest.py           mise en forme du résumé (HTML, texte, SMS)
├── notify.py           envoi email (SMTP) et SMS (Twilio)
├── logging_setup.py    logging centralisé
└── collectors/
    ├── base.py         registre des collecteurs + exécution tolérante aux pannes
    ├── rss.py          collecteur RSS/Atom (avec cache de flux)
    ├── api.py          collecteur API JSON générique
    └── scrape.py       collecteur scraping (sélecteurs CSS)

config/   config.example.yaml (générique) · cotedivoire.yaml (veille CI prête)
tools/    test_feeds.py (teste des URL RSS) · inspect_page.py (devine les sélecteurs)
tests/    suite pytest
```

## Installation

```bash
poetry install            # crée l'environnement et installe tout (dont les outils dev)
```

## Démarrage rapide

```bash
# 1. Tester quels sites ont un flux RSS exploitable
poetry run python tools/test_feeds.py

# 2. Lancer la veille ivoirienne (collecte + envoi)
poetry run vigie --config config/cotedivoire.yaml
```

## Configuration

1. Édite `config/cotedivoire.yaml` : destinataires email, et active/désactive les sources.
2. Renseigne les **secrets en variables d'environnement** (jamais dans le YAML).
   Copie `.env.example` en `.env` et charge-le, ou exporte directement :

```bash
export SMTP_USER="apikey"            # SendGrid : littéralement "apikey"
export SMTP_PASSWORD="ta_cle_smtp"
export TWILIO_SID="ACxxxxxxxx"       # uniquement si SMS activé
export TWILIO_TOKEN="ton_token"
```

> Email : préfère un service transactionnel (Brevo, SendGrid, Mailgun, AWS SES)
> à un SMTP perso, sinon le résumé risque d'atterrir en spam.

### Catégories (classement hybride)

Chaque information collectée est rangée dans une **catégorie**, et le résumé est
regroupé par catégorie (la source reste affichée à côté de chaque titre). La
catégorie est déterminée ainsi :

1. **Source thématique** : si la source déclare `category:`, elle l'emporte.
2. **Source généraliste** : sinon, on prend la première catégorie de la taxonomie
   `categories:` dont un mot-clé apparaît dans le titre/résumé (**l'ordre = la priorité**).
3. **Sans correspondance** : l'info tombe dans « Divers » (affichée en dernier).

```yaml
categories:                         # taxonomie pour le classement auto
  "Économie & Business": ["marché", "investissement", "CEPICI"]
  "Agriculture":         ["cacao", "anacarde", "hévéa"]

sources:
  - name: "AIP Agriculture"
    type: rss
    url: "https://www.aip.ci/category/rubriques/agriculture/feed/"
    category: "Agriculture"      # catégorie fixe (prioritaire)
  - name: "Koaci"
    type: scrape
    url: "https://www.koaci.com/"
    # pas de category -> chaque article est classé auto par mots-clés
```

Astuce: utilise **les mêmes libellés** dans `categories:` et dans les `category:`
des sources pour que thématiques et généralistes se retrouvent dans la même section.
La catégorie est calculée à la collecte et **stockée en base** (colonne `category`,
migration automatique des bases existantes).

### Ajouter une source RSS

```bash
poetry run python tools/test_feeds.py https://unsite.com/feed/
```
S'il renvoie, copie le bloc YAML affiché dans la section `sources:`.
Astuce : tout site WordPress expose son flux en ajoutant `/feed/` à l'URL.

### Ajouter une source à scraper (site sans RSS)

```bash
poetry run python tools/inspect_page.py https://www.koaci.com/
```
L'outil repère les blocs d'articles, montre un aperçu, et te donne un bloc
`type: scrape` prêt à coller. Si rien n'est trouvé, la page est sûrement rendue
en JavaScript → scraping simple impossible.

### Ajouter un nouveau type de collecteur

Crée un module dans `src/vigie/collectors/` et décore ta fonction :

```python
from vigie.collectors.base import register
from vigie.models import Item

@register("mon_type")
def collect_mon_type(source: dict) -> list[Item]:
    ...
```
Puis importe-le dans `collectors/__init__.py` (effet de bord d'enregistrement).

## Le radar « emploi caché »

Les vrais postes cachés ne sont pas publiés: on les anticipe via 3 leviers,
tous présents dans la config ivoirienne:
1. **Offres publiques**: Novojob, Educarriere (scraping).
2. **Appels d'offres / à projets**: un marché qui démarre annonce des recrutements.
3. **Signaux faibles**: on filtre l'actu éco sur des mots comme *« recrute »,
   « lève des fonds », « inaugure une usine », « s'implante », « investissement »*.

## Utilisation

```bash
poetry run vigie --config config/cotedivoire.yaml            # collecte + envoi
poetry run vigie --config config/cotedivoire.yaml --collect  # collecte seule
poetry run vigie --config config/cotedivoire.yaml --send     # envoi seul
poetry run vigie --config config/cotedivoire.yaml -v         # logs détaillés
```

Collecte et envoi sont **découplés** grâce à la base SQLite: on peut collecter
plusieurs fois par jour et n'envoyer le résumé qu'une fois.

## Planification (résumé quotidien)

Via `cron` (`crontab -e`) — collecter régulièrement, n'envoyer qu'une fois par jour (ex. à 8h du matin).
Adapte le chemin vers ton projet et la config.:

```cron
0 */3 * * * cd /chemin/vigie && poetry run vigie --config config/cotedivoire.yaml --collect >> agg.log 2>&1
0 8   * * * cd /chemin/vigie && poetry run vigie --config config/cotedivoire.yaml --send    >> agg.log 2>&1
```

Pense à charger tes variables d'environnement dans le contexte du cron.

## Développement

```bash
poetry run pytest        # lance les tests
poetry run ruff check .  # lint
poetry run ruff format . # formatage
```

## Pistes d'extension

- **Résumé IA**: condenser chaque article en une phrase et regrouper les doublons inter-sources.
- **Webhook** au lieu de cron (déclenchement à la demande).
- **Serverless** (AWS Lambda + EventBridge) pour ne rien héberger.
- **Tableau de bord** web pour gérer les sources sans toucher au YAML.
