"""Composition root and application entry point for StationeryStop."""

from stationerystop.repositories import CSVItemRepository, CSVOrderRepository
from stationerystop.services import CouponService, Save10DiscountStrategy, StationeryStore
from stationerystop.ui import StationeryStopApp


def main() -> None:
    """Wire dependencies and start the StationeryStop console application."""
    item_repository = CSVItemRepository("data/stationery.csv")
    order_repository = CSVOrderRepository("data/orders.csv")

    store = StationeryStore(item_repo=item_repository, order_repo=order_repository)
    coupon_service = CouponService(strategies=[Save10DiscountStrategy()])

    app = StationeryStopApp(store=store, coupon_service=coupon_service)
    app.run()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSession terminated safely.")