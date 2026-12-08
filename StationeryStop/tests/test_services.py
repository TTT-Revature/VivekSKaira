"""Unit tests for CouponService and StationeryStore business operations."""

import pytest
from stationerystop.exceptions import InvalidCouponError
from stationerystop.models import Cart, StationeryItem


def test_coupon_validation_rules(coupon_service):
    # Valid coupon with subtotal >= 300
    strategy = coupon_service.validate_and_get_strategy("save10", 300.0)
    assert strategy.calculate_discount(300.0) == 30.0

    # Valid coupon with subtotal < 300 raises InvalidCouponError
    with pytest.raises(InvalidCouponError):
        coupon_service.validate_and_get_strategy("SAVE10", 299.99)

    # Unknown coupon code raises InvalidCouponError
    with pytest.raises(InvalidCouponError):
        coupon_service.validate_and_get_strategy("SAVE20", 500.0)


def test_store_search_case_insensitive(temp_store):
    results = temp_store.search_by_name("pen")
    codes = {item.code for item in results}
    assert codes == {"P01", "P02"}


def test_store_low_stock_alert(temp_store):
    low_items = temp_store.get_low_stock_items(threshold=5)
    codes = {item.code for item in low_items}
    # P02 has 0 stock, N02 has 4 stock
    assert codes == {"P02", "N02"}


def test_store_add_update_remove_persists(temp_store):
    new_item = StationeryItem("F02", "Ring Binder", "Files", 120.0, 15)
    temp_store.add_item(new_item)

    with pytest.raises(ValueError):
        temp_store.add_item(new_item)  # Duplicate code rejected

    temp_store.update_item_price("F02", 135.0)
    temp_store.update_item_stock("F02", 8)
    assert temp_store.get_item("F02").price == 135.0
    assert temp_store.get_item("F02").stock == 8

    assert temp_store.remove_item("F02") is True
    assert temp_store.get_item("F02") is None


def test_place_order_deducts_stock_and_updates_sales_summary(temp_store):
    cart = Cart()
    cart.add_item(temp_store.get_item("N01"), 3)  # 3 * 45 = 135
    cart.add_item(temp_store.get_item("P01"), 2)  # 2 * 60 = 120

    order_no = temp_store.place_order(cart)
    assert order_no == 1601
    assert temp_store.get_item("N01").stock == 27
    assert temp_store.get_item("P01").stock == 38

    summary = temp_store.get_sales_summary()
    assert summary["total_orders"] == 1
    assert summary["total_sales"] == 255.00
    assert summary["top_items"][0] == ("A4 Notebook (N01)", 3)