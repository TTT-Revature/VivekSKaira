"""Shared pytest fixtures for domain models, repositories, and store services."""

import pytest
from stationerystop.models import Cart, StationeryItem
from stationerystop.repositories import CSVItemRepository, CSVOrderRepository
from stationerystop.services import CouponService, Save10DiscountStrategy, StationeryStore


@pytest.fixture
def sample_items() -> list[StationeryItem]:
    """Return a standard catalog set matching project specifications."""
    return [
        StationeryItem("P01", "Ball Pen Pack (10)", "Writing", 60.0, 40),
        StationeryItem("P02", "Gel Pen Set", "Writing", 90.0, 0),
        StationeryItem("N01", "A4 Notebook", "Paper", 45.0, 30),
        StationeryItem("N02", "Sticky Notes", "Paper", 35.0, 4),
        StationeryItem("D01", "Desk Organiser", "Desk", 350.0, 6),
    ]


@pytest.fixture
def temp_store(tmp_path, sample_items) -> StationeryStore:
    """Create an isolated StationeryStore backed by temporary CSV files."""
    items_csv = tmp_path / "stationery.csv"
    orders_csv = tmp_path / "orders.csv"

    item_repo = CSVItemRepository(items_csv)
    order_repo = CSVOrderRepository(orders_csv)

    item_repo.save_all({item.code: item for item in sample_items})
    return StationeryStore(item_repo=item_repo, order_repo=order_repo)


@pytest.fixture
def populated_cart(sample_items) -> Cart:
    """Return a cart matching the sample bill (4 x A4 Notebook + 1 x Desk Organiser = 530.00)."""
    cart = Cart()
    notebook = next(i for i in sample_items if i.code == "N01")
    organiser = next(i for i in sample_items if i.code == "D01")
    cart.add_item(notebook, 4)
    cart.add_item(organiser, 1)
    return cart


@pytest.fixture
def coupon_service() -> CouponService:
    """Return a CouponService configured with SAVE10."""
    return CouponService([Save10DiscountStrategy()])