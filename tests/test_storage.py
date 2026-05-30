from vigie.models import Item
from vigie.storage import Storage


def test_dedup_and_unsent_flow(tmp_path):
    db = str(tmp_path / "t.db")
    storage = Storage(db)

    it = Item(source="S", title="T", url="http://x")
    assert storage.add_item(it) is True  # nouveau
    assert storage.add_item(it) is False  # doublon ignoré

    unsent = storage.get_unsent()
    assert len(unsent) == 1
    assert unsent[0].title == "T"
    assert unsent[0].uid == it.uid

    storage.mark_sent([it.uid])
    assert storage.get_unsent() == []


def test_add_items_counts_only_new(tmp_path):
    storage = Storage(str(tmp_path / "t.db"))
    items = [
        Item(source="S", title="A", url="http://a"),
        Item(source="S", title="B", url="http://b"),
        Item(source="S", title="A", url="http://a"),  # doublon
    ]
    assert storage.add_items(items) == 2
