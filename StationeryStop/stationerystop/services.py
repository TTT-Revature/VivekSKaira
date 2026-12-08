"""Business services for discount strategies, store catalog management, and reporting."""

from collections import defaultdict
from stationerystop.exceptions import InvalidCouponError
from stationerystop.interfaces import DiscountStrategy, ItemRepository, OrderRepository
from stationerystop.models import Cart, StationeryItem
from stationerystop.repositories import CSVItemRepository, CSVOrderRepository


class Save10DiscountStrategy(DiscountStrategy):
    """Grants 10% off when order subtotal is at least Rs. 300."""

    DISCOUNT_RATE = 0.10
    MIN_SUBTOTAL = 300.0

    @property
    def code(self) -> str:
        """Return coupon code SAVE10."""
        return "SAVE10"

    @property
    def description(self) -> str:
        """Return receipt label."""
        return "Coupon SAVE10 (10%)"

    def calculate_discount(self, subtotal: float) -> float:
        """Validate minimum subtotal threshold and return 10% discount."""
        if subtotal < self.MIN_SUBTOTAL:
            raise InvalidCouponError(
                f"Coupon {self.code} requires a minimum subtotal of Rs. {self.MIN_SUBTOTAL:.2f}."
            )
        return round(subtotal * self.DISCOUNT_RATE, 2)


class CouponService:
    """Registry that resolves coupon codes into DiscountStrategy instances (OCP)."""

    def __init__(self, strategies: list[DiscountStrategy] | None = None):
        """Register available promotional strategies."""
        default_strategies = strategies if strategies is not None else [Save10DiscountStrategy()]
        self._strategies: dict[str, DiscountStrategy] = {
            strategy.code.upper(): strategy for strategy in default_strategies
        }

    def validate_and_get_strategy(self, raw_code: str, subtotal: float) -> DiscountStrategy:
        """Look up coupon code and validate its applicability against `subtotal`."""
        cleaned = raw_code.strip().upper()
        strategy = self._strategies.get(cleaned)
        if not strategy:
            raise InvalidCouponError("Invalid coupon code.")
        # Trigger strategy validation (raises InvalidCouponError if rules fail)
        strategy.calculate_discount(subtotal)
        return strategy


class StationeryStore:
    """Core store service orchestrating inventory, search, checkout, and analytics."""

    def __init__(
        self,
        item_repo: ItemRepository | None = None,
        order_repo: OrderRepository | None = None,
    ):
        """Initialize store with injected repositories and load initial inventory."""
        self.item_repo: ItemRepository = item_repo or CSVItemRepository()
        self.order_repo: OrderRepository = order_repo or CSVOrderRepository()
        self.items: dict[str, StationeryItem] = {}
        self.items_file_found: bool = True
        self.load_items()

    def load_items(self) -> None:
        """Load items from repository and notify if backing file was missing."""
        self.items, self.items_file_found = self.item_repo.load_all()
        if not self.items_file_found:
            print("Notice: Item data file not found. Starting with an empty item list.")

    def save_items(self) -> None:
        """Persist current inventory state via repository."""
        self.item_repo.save_all(self.items)

    def get_item(self, code: str) -> StationeryItem | None:
        """Find an item by its unique code (case-insensitive)."""
        return self.items.get(code.strip().upper())

    def add_item(self, item: StationeryItem) -> None:
        """Register a new unique item and save changes immediately."""
        if item.code in self.items:
            raise ValueError(f"Item code '{item.code}' already exists.")
        self.items[item.code] = item
        self.save_items()

    def update_item_price(self, code: str, new_price: float) -> None:
        """Update price of an existing item and persist."""
        item = self.get_item(code)
        if not item:
            raise KeyError(f"Item code '{code}' not found.")
        item.update_price(new_price)
        self.save_items()

    def update_item_stock(self, code: str, new_stock: int) -> None:
        """Update stock of an existing item and persist."""
        item = self.get_item(code)
        if not item:
            raise KeyError(f"Item code '{code}' not found.")
        item.update_stock(new_stock)
        self.save_items()

    def remove_item(self, code: str) -> bool:
        """Remove an item by code and save inventory if found."""
        normalized = code.strip().upper()
        if normalized not in self.items:
            return False
        del self.items[normalized]
        self.save_items()
        return True

    def search_by_name(self, keyword: str) -> list[StationeryItem]:
        """Return items whose name contains `keyword` (case-insensitive)."""
        query = keyword.strip().lower()
        return [item for item in self.items.values() if query in item.name.lower()]

    def get_items_by_category(self) -> dict[str, list[StationeryItem]]:
        """Group inventory under the standard categories."""
        grouped: dict[str, list[StationeryItem]] = {
            cat: [] for cat in StationeryItem.VALID_CATEGORIES
        }
        for item in self.items.values():
            grouped.setdefault(item.category, []).append(item)
        return grouped

    def get_low_stock_items(self, threshold: int = 5) -> list[StationeryItem]:
        """Return items with stock strictly below `threshold`."""
        return [item for item in self.items.values() if item.stock < threshold]

    def place_order(self, cart: Cart) -> int:
        """Validate stock, deduct purchased quantities, persist order, and save inventory."""
        if cart.is_empty():
            raise ValueError("Cannot place an order with an empty cart.")

        for entry in cart.items.values():
            if not entry.item.is_available(entry.quantity):
                raise ValueError(
                    f"Insufficient stock for {entry.item.name}. Available: {entry.item.stock}."
                )

        order_no = self.order_repo.get_next_order_number()

        for entry in cart.items.values():
            entry.item.reduce_stock(entry.quantity)

        self.order_repo.append_order(order_no, cart)
        self.save_items()
        return order_no

    def get_sales_summary(self) -> dict:
        """Aggregate total orders, revenue, and top 3 best-selling items from order logs."""
        rows = self.order_repo.read_all_rows()
        order_ids: set[str] = set()
        total_sales = 0.0
        qty_by_item: dict[str, int] = defaultdict(int)

        for row in rows:
            order_ids.add(row["order_no"])
            total_sales += float(row["line_total"])
            label = f"{row['name']} ({row['code']})"
            qty_by_item[label] += int(row["qty"])

        top_3 = sorted(qty_by_item.items(), key=lambda pair: pair[1], reverse=True)[:3]
        return {
            "total_orders": len(order_ids),
            "total_sales": round(total_sales, 2),
            "top_items": top_3,
        }