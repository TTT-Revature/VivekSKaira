"""Unit tests for StationeryItem, CartItem, and Cart domain models."""

import pytest
from stationerystop.models import Cart, StationeryItem
from stationerystop.services import Save10DiscountStrategy


def test_stationery_item_validation():
    with pytest.raises(ValueError):
        StationeryItem("X01", "Bad Price", "Writing", 0, 10)
    with pytest.raises(ValueError):
        StationeryItem("X02", "Bad Stock", "Writing", 10, -1)
    with pytest.raises(ValueError):
        StationeryItem("X03", "Bad Cat", "Electronics", 10, 5)


def test_stationery_item_reduce_stock():
    item = StationeryItem("P01", "Pen", "Writing", 10.0, 5)
    assert item.is_available(5) is True
    item.reduce_stock(3)
    assert item.stock == 2
    with pytest.raises(ValueError):
        item.reduce_stock(3)


def test_cart_merges_duplicate_items_and_enforces_stock():
    item = StationeryItem("N01", "A4 Notebook", "Paper", 45.0, 5)
    cart = Cart()

    ok1, _ = cart.add_item(item, 2)
    ok2, _ = cart.add_item(item, 2)
    ok3, msg3 = cart.add_item(item, 2)  # Exceeds stock of 5

    assert ok1 is True
    assert ok2 is True
    assert len(cart.items) == 1
    assert cart.get_quantity("N01") == 4
    assert ok3 is False
    assert "Only 5 in stock" in msg3


def test_cart_out_of_stock_rejected():
    oos_item = StationeryItem("P02", "Gel Pen Set", "Writing", 90.0, 0)
    cart = Cart()
    ok, msg = cart.add_item(oos_item, 1)
    assert ok is False
    assert "out of stock" in msg


def test_cart_update_and_remove():
    item = StationeryItem("N01", "A4 Notebook", "Paper", 45.0, 10)
    cart = Cart()
    cart.add_item(item, 3)

    ok, _ = cart.update_quantity("N01", 5)
    assert ok is True
    assert cart.get_quantity("N01") == 5

    # Setting quantity to 0 removes the item
    ok_zero, _ = cart.update_quantity("N01", 0)
    assert ok_zero is True
    assert cart.is_empty() is True


def test_cart_billing_totals_with_save10_and_gst(populated_cart):
    # Matches exact sample run: 4*45 + 1*350 = 530.00 -> -53.00 -> +12% GST (57.24) = 534.24
    totals = populated_cart.calculate_totals(Save10DiscountStrategy())
    assert totals["subtotal"] == 530.00
    assert totals["discount"] == 53.00
    assert totals["gst"] == 57.24
    assert totals["grand_total"] == 534.24