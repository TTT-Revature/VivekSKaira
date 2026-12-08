"""CSV persistence implementations for inventory and order history."""

import csv
from pathlib import Path
from stationerystop.interfaces import ItemRepository, OrderRepository
from stationerystop.models import Cart, StationeryItem


class CSVItemRepository(ItemRepository):
    """Reads and writes stationery catalog records to a CSV file."""

    HEADERS = ["code", "name", "category", "price", "stock"]

    def __init__(self, filepath: str | Path = "data/stationery.csv"):
        """Configure repository with target CSV file path."""
        self.filepath = Path(filepath)

    def load_all(self) -> tuple[dict[str, StationeryItem], bool]:
        """Load items from CSV. Returns ({}, False) if file does not exist."""
        items: dict[str, StationeryItem] = {}
        try:
            with self.filepath.open(mode="r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if not row.get("code"):
                        continue
                    item = StationeryItem(
                        code=row["code"],
                        name=row["name"],
                        category=row["category"],
                        price=float(row["price"]),
                        stock=int(row["stock"]),
                    )
                    items[item.code] = item
            return items, True
        except FileNotFoundError:
            return {}, False

    def save_all(self, items: dict[str, StationeryItem]) -> None:
        """Write all items to the CSV file, creating parent directories if needed."""
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        with self.filepath.open(mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(self.HEADERS)
            for item in items.values():
                price_val = int(item.price) if item.price.is_integer() else round(item.price, 2)
                writer.writerow([item.code, item.name, item.category, price_val, item.stock])


class CSVOrderRepository(OrderRepository):
    """Appends completed order lines and queries historical order rows from CSV."""

    HEADERS = ["order_no", "code", "name", "qty", "unit_price", "line_total"]

    def __init__(self, filepath: str | Path = "data/orders.csv", starting_order_no: int = 1601):
        """Configure repository with target orders CSV path and initial order seed."""
        self.filepath = Path(filepath)
        self.starting_order_no = starting_order_no

    def get_next_order_number(self) -> int:
        """Compute next running order number based on existing orders."""
        rows = self.read_all_rows()
        if not rows:
            return self.starting_order_no
        max_no = max(int(row["order_no"]) for row in rows if row.get("order_no"))
        return max_no + 1

    def append_order(self, order_no: int, cart: Cart) -> None:
        """Append each line item in `cart` under `order_no` to orders.csv."""
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        write_header = not self.filepath.exists() or self.filepath.stat().st_size == 0

        with self.filepath.open(mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if write_header:
                writer.writerow(self.HEADERS)

            for entry in cart.items.values():
                unit_p = int(entry.item.price) if entry.item.price.is_integer() else round(entry.item.price, 2)
                line_t = int(entry.line_total) if entry.line_total.is_integer() else round(entry.line_total, 2)
                writer.writerow([
                    order_no,
                    entry.item.code,
                    entry.item.name,
                    entry.quantity,
                    unit_p,
                    line_t,
                ])

    def read_all_rows(self) -> list[dict[str, str]]:
        """Read all order line dictionaries; return empty list if file is missing."""
        try:
            with self.filepath.open(mode="r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                return [row for row in reader if row.get("order_no")]
        except FileNotFoundError:
            return []