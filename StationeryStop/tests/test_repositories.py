"""Unit tests for CSVItemRepository and CSVOrderRepository."""

from stationerystop.models import Cart, StationeryItem
from stationerystop.repositories import CSVItemRepository, CSVOrderRepository


def test_missing_stationery_csv_returns_empty_and_false(tmp_path):
    repo = CSVItemRepository(tmp_path / "non_existent.csv")
    items, found = repo.load_all()
    assert items == {}
    assert found is False


def test_item_repository_round_trip(tmp_path):
    repo = CSVItemRepository(tmp_path / "stationery.csv")
    original = {
        "P01": StationeryItem("P01", "Ball Pen", "Writing", 60.0, 12),
    }
    repo.save_all(original)
    loaded, found = repo.load_all()

    assert found is True
    assert "P01" in loaded
    assert loaded["P01"].name == "Ball Pen"
    assert loaded["P01"].stock == 12


def test_order_repository_increments_order_numbers(tmp_path):
    order_repo = CSVOrderRepository(tmp_path / "orders.csv", starting_order_no=1601)
    assert order_repo.get_next_order_number() == 1601

    cart = Cart()
    cart.add_item(StationeryItem("N01", "A4 Notebook", "Paper", 45.0, 10), 2)
    order_repo.append_order(1601, cart)

    assert order_repo.get_next_order_number() == 1602
    rows = order_repo.read_all_rows()
    assert len(rows) == 1
    assert rows[0]["line_total"] == "90"