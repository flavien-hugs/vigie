# Agrégateur d'information — Côte d'Ivoire

Collecte l'actualité depuis des flux **RSS**, des **API JSON** et par **scraping**,
déduplique, puis envoie chaque jour un **résumé thématique** par email (et SMS optionnel).
Pré-configuré pour la veille ivoirienne : business, agriculture, plan de développement,
éducation, santé, politique, économie, bien-être, et un **radar « emploi caché »**.

## Architecture

```
Sources (RSS / API / scrape)  →  collectors.py  ─┐
                                                 ▼
                                    storage.py (SQLite, déduplication)
                                                 │
                                                 ▼
            digest.py (HTML + texte + SMS)  →  notify.py (email / SMS)
                                                 ▲
                                    aggregator.py (orchestration + CLI)
```

| Fichier                    | Rôle                                                        |
|----------------------------|-------------------------------------------------------------|
| `aggregator.py`            | point d'entrée (CLI `--collect` / `--send`)                 |
| `collectors.py`            | collecte RSS / API / scraping + filtrage + cache des flux   |
| `storage.py`               | base SQLite, déduplication, suivi des envois                |
| `digest.py`                | mise en forme du résumé (HTML, texte, SMS)                  |
| `notify.py`                | envoi email (SMTP) et SMS (Twilio)                          |
| `config.yaml`              | exemple générique commenté (RSS + API + scrape)             |
| `config_cotedivoire.yaml`  | **config prête** pour la veille ivoirienne par thème        |
| `test_feeds.py`            | outil : teste des URL de flux RSS candidates                |
| `inspect_page.py`          | outil : devine les sélecteurs CSS d'une page à scraper      |
| `requirements.txt`         | dépendances                                                 |

## Installation

```bash
pip install -r requirements.txt
```

## Démarrage rapide

```bash
# 1. Tester quels sites ont un flux RSS exploitable
python test_feeds.py

# 2. Lancer la veille ivoirienne (collecte + envoi)
python aggregator.py --config config_cotedivoire.yaml
```

## Configuration

1. Édite `config_cotedivoire.yaml` : destinataires email, et active/désactive les sources.
2. Renseigne les **secrets en variables d'environnement** (jamais dans le fichier) :

```bash
export SMTP_USER="apikey"            # SendGrid : littéralement "apikey"
export SMTP_PASSWORD="ta_cle_smtp"
export TWILIO_SID="ACxxxxxxxx"       # uniquement si SMS activé
export TWILIO_TOKEN="ton_token"
```

> Email : préfère un service transactionnel (Brevo, SendGrid, Mailgun, AWS SES)
> à un SMTP perso, sinon le résumé risque d'atterrir en spam.

### Ajouter une source RSS

```bash
python test_feeds.py https://unsite.com/feed/
```
S'il renvoie ✅, copie le bloc YAML affiché dans la section `sources:`.
Astuce : tout site WordPress expose son flux en ajoutant `/feed/` à l'URL
du site ou de n'importe quelle catégorie.

### Ajouter une source à scraper (site sans RSS)

```bash
python inspect_page.py https://www.koaci.com/
```
L'outil repère les blocs d'articles, montre un aperçu, et te donne un bloc
`type: scrape` prêt à coller (à vérifier/ajuster). Si rien n'est trouvé, la
page est sûrement rendue en JavaScript → scraping simple impossible
(option : générer un flux via un service type RSS.app).

## Le radar « emploi caché »

Les vrais postes cachés ne sont pas publiés : on les anticipe via 3 leviers,
tous présents dans la config ivoirienne :
1. **Offres publiques** : Novojob, Educarriere (scraping).
2. **Appels d'offres / à projets** : un marché qui démarre annonce des recrutements.
3. **Signaux faibles** : on filtre l'actu éco sur des mots comme *« recrute »,
   « lève des fonds », « inaugure une usine », « s'implante », « investissement »* —
   une entreprise qui grandit embauche avant de publier.

## Utilisation

```bash
python aggregator.py --config config_cotedivoire.yaml            # collecte + envoi
python aggregator.py --config config_cotedivoire.yaml --collect  # collecte seule
python aggregator.py --config config_cotedivoire.yaml --send     # envoi seul
```

Collecte et envoi sont **découplés** grâce à la base SQLite : on peut collecter
plusieurs fois par jour et n'envoyer le résumé qu'une fois.

## Planification (résumé quotidien)

Via `cron` (`crontab -e`) — collecter régulièrement, n'envoyer qu'une fois :

```cron
0 */3 * * * cd /chemin/aggregator && python3 aggregator.py --config config_cotedivoire.yaml --collect >> agg.log 2>&1
0 8   * * * cd /chemin/aggregator && python3 aggregator.py --config config_cotedivoire.yaml --send    >> agg.log 2>&1
```

Pense à charger tes variables d'environnement dans le contexte du cron
(ex. un script wrapper qui fait `source ~/.agg_env` avant l'appel).

## Pistes d'extension

- **Résumé IA** : condenser chaque article en une phrase et regrouper les doublons inter-sources.
- **Webhook** au lieu de cron (déclenchement à la demande).
- **Serverless** (AWS Lambda + EventBridge) pour ne rien héberger.
- **Tableau de bord** web pour gérer les sources sans toucher au YAML.

## Note

Tester d'abord avec les flux RSS (les plus fiables : AIP, etc.), puis ajouter
le scraping site par site avec `inspect_page.py`.
