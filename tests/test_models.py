from vigie.models import Item


def test_uid_is_stable_and_short():
    a = Item(source="S", title="T", url="http://x")
    b = Item(source="S", title="T", url="http://x")
    assert a.uid == b.uid
    assert len(a.uid) == 16


def test_uid_changes_with_content():
    a = Item(source="S", title="T", url="http://x")
    b = Item(source="S", title="T2", url="http://x")
    assert a.uid != b.uid


def test_matches_keywords():
    it = Item(source="S", title="Le PND avance", summary="investissement")
    assert it.matches_keywords(["pnd"])  # insensible à la casse
    assert it.matches_keywords(["investissement"])  # cherche aussi dans le résumé
    assert not it.matches_keywords(["agriculture"])
    assert it.matches_keywords(None)  # pas de filtre -> tout passe
    assert it.matches_keywords([])  # idem
