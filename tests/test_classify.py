from vigie.classify import DEFAULT_CATEGORY, classify, classify_all
from vigie.models import Item

TAXONOMY = {
    "Économie": ["investissement", "marché"],
    "Agriculture": ["cacao", "anacarde"],
    "Santé": ["hôpital", "vaccin"],
}


def test_source_category_wins_over_keywords():
    # L'article parle de cacao mais la source a imposé "Économie".
    it = Item(source="S", title="Le cacao bat des records", category="Économie")
    assert classify(it, TAXONOMY) == "Économie"


def test_keyword_classification_when_no_source_category():
    it = Item(source="S", title="Bonne récolte d'anacarde cette année")
    assert classify(it, TAXONOMY) == "Agriculture"


def test_matches_in_summary_too():
    it = Item(source="S", title="Annonce", summary="ouverture d'un hôpital")
    assert classify(it, TAXONOMY) == "Santé"


def test_first_matching_category_wins():
    # Contient à la fois "marché" (Économie, listé avant) et "cacao" (Agriculture).
    it = Item(source="S", title="Le marché du cacao")
    assert classify(it, TAXONOMY) == "Économie"


def test_fallback_to_divers():
    it = Item(source="S", title="Sujet sans mot-clé connu")
    assert classify(it, TAXONOMY) == DEFAULT_CATEGORY


def test_classify_all_mutates_in_place():
    items = [
        Item(source="S", title="récolte de cacao"),
        Item(source="S", title="rien de pertinent"),
    ]
    classify_all(items, TAXONOMY)
    assert items[0].category == "Agriculture"
    assert items[1].category == DEFAULT_CATEGORY
