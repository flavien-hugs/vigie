from vigie import digest
from vigie.models import Item


def _items():
    return [
        Item(source="AIP", title="Titre A", url="http://a", category="Économie"),
        Item(source="Koaci", title="Titre B", url="http://b", category="Économie"),
        Item(source="AIP", title="Titre C", category="Santé"),
    ]


def test_group_by_category():
    grouped = digest.group_by_category(_items())
    assert set(grouped) == {"Économie", "Santé"}
    assert len(grouped["Économie"]) == 2


def test_divers_is_last():
    items = [
        Item(source="S", title="x", category="Divers"),
        Item(source="S", title="y", category="Économie"),
    ]
    assert list(digest.group_by_category(items)) == ["Économie", "Divers"]


def test_uncategorized_falls_back_to_divers():
    grouped = digest.group_by_category([Item(source="S", title="x")])
    assert "Divers" in grouped


def test_build_text_shows_category_and_source():
    text = digest.build_text(_items())
    assert "== Économie (2) ==" in text
    assert "Titre A" in text
    assert "[AIP]" in text  # source affichée
    assert "Total : 3 infos" in text


def test_build_html_escapes_and_links():
    items = [Item(source="S", title="<b>x</b>", url="http://x?a=1&b=2", category="Éco")]
    out = digest.build_html(items)
    assert "&lt;b&gt;x&lt;/b&gt;" in out  # titre échappé
    assert "a=1&amp;b=2" in out  # URL échappée
    assert 'href="http://x?a=1&amp;b=2"' in out


def test_empty_digests():
    assert "Aucune nouvelle information" in digest.build_text([])
    assert "Aucune nouvelle information" in digest.build_html([])
    assert "aucune nouvelle info" in digest.build_sms_summary([])


def test_sms_summary_truncated():
    out = digest.build_sms_summary(_items(), max_len=20)
    assert len(out) <= 20
