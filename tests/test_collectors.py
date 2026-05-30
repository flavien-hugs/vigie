from vigie.collectors import collect_all, get_collector
from vigie.collectors.api import dig
from vigie.collectors.base import register


def test_registry_has_builtin_types():
    assert get_collector("rss") is not None
    assert get_collector("api") is not None
    assert get_collector("scrape") is not None
    assert get_collector("inexistant") is None


def test_dig_follows_pointed_path():
    data = {"data": {"articles": [{"title": "Hello"}]}}
    assert dig(data, "data.articles.0.title") == "Hello"
    assert dig(data, "data.absent") is None
    assert dig(data, "") == data


def test_collect_all_isolates_failing_source():
    @register("boom")
    def _boom(source):
        raise RuntimeError("source cassée")

    sources = [
        {"name": "ok", "type": "static"},
        {"name": "ko", "type": "boom"},
    ]

    @register("static")
    def _static(source):
        from vigie.models import Item

        return [Item(source=source["name"], title="X")]

    items = collect_all(sources)
    # La source en erreur est ignorée, l'autre est bien collectée.
    assert [it.title for it in items] == ["X"]


def test_collect_all_applies_source_keywords():
    from vigie.models import Item

    @register("kwtest")
    def _kw(source):
        return [
            Item(source="s", title="parle de PND"),
            Item(source="s", title="autre sujet"),
        ]

    items = collect_all([{"name": "s", "type": "kwtest", "keywords": ["pnd"]}])
    assert [it.title for it in items] == ["parle de PND"]


def test_collect_all_applies_source_category():
    from vigie.models import Item

    @register("cattest")
    def _cat(source):
        return [Item(source="s", title="x")]

    items = collect_all([{"name": "s", "type": "cattest", "category": "Agriculture"}])
    assert items[0].category == "Agriculture"
