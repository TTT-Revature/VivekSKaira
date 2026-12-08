"""Domain entities representing store products, cart entries, and shopping carts."""

from dataclasses import dataclass
from stationerystop.interfaces import DiscountStrategy


class StationeryItem:
    """Represents a single stationery product with encapsulated stock/price rules."""

    VALID_CATEGORIES: tuple[str, ...] = ("Writing", "Paper", "Files", "Desk")

    def __init__(self, code: str, name: str, category: str, price: float, stock: int):
        """Initialize a validated stationery item."""
        cleaned_code = code.strip().upper()
        cleaned_name = name.strip()
        cleaned_category = category.strip().title()

        if not cleaned_code:
            raise ValueError("Item code cannot be empty.")
        if not cleaned_name:
            raise ValueError("Item name cannot be empty.")
        if cleaned_category not in self.VALID_CATEGORIES:
            raise ValueError(f"Category must be one of {self.VALID_CATEGORIES}.")
        if price <= 0:
            raise ValueError("Price must be greater than zero.")
        if stock < 0:
            raise ValueError("Stock cannot be negative.")

        self.code: str = cleaned_code
        self.name: str = cleaned_name
        self.category: str = cleaned_category
        self.price: float = float(price)
        self.stock: int = int(stock)

    def is_available(self, quantity: int = 1) -> bool:
        """Return True if at least `quantity` units are in stock."""
        return quantity > 0 and self.stock >= quantity

    def reduce_stock(self, quantity: int) -> None:
        """Deduct `quantity` units after confirming sufficient stock."""
        if quantity <= 0:
            raise ValueError("Reduction quantity must be positive.")
        if quantity > self.stock:
            raise ValueError(f"Insufficient stock for {self.name}. Available: {self.stock}")
        self.stock -= quantity

    def update_price(self, new_price: float) -> None:
        """Update unit price ensuring a strictly positive value."""
        if new_price <= 0:
            raise ValueError("Price must be greater than zero.")
        self.price = float(new_price)

    def update_stock(self, new_stock: int) -> None:
        """Update stock level ensuring a non-negative integer."""
        if new_stock < 0:
            raise ValueError("Stock cannot be negative.")
        self.stock = int(new_stock)

    def __str__(self) -> str:
        """Format item details for console catalog listings."""
        status = "Out of stock" if self.stock == 0 else f"Stock: {self.stock}"
        return f"[{self.code}] {self.name:<24} | Rs. {self.price:>6.2f} | {status}"


@dataclass
class CartItem:
    """Associates a StationeryItem with a selected purchase quantity."""

    item: StationeryItem
    quantity: int

    @property
    def line_total(self) -> float:
        """Return total price for this cart line."""
        return round(self.item.price * self.quantity, 2)

    def __str__(self) -> str:
        """Return formatted cart line representation."""
        return (
            f"[{self.item.code}] {self.item.name:<22} "
            f"{self.quantity} x {self.item.price:>6.2f} = {self.line_total:>7.2f}"
        )


class Cart:
    """Manages selected items, merges duplicate additions, and computes bill totals."""

    GST_RATE: float = 0.12

    def __init__(self):
        """Initialize an empty cart keyed by uppercase item code."""
        self.items: dict[str, CartItem] = {}

    def is_empty(self) -> bool:
        """Return True when no items are in the cart."""
        return len(self.items) == 0

    def get_quantity(self, code: str) -> int:
        """Return quantity currently in cart for `code` (0 if absent)."""
        entry = self.items.get(code.strip().upper())
        return entry.quantity if entry else 0

    def add_item(self, item: StationeryItem, quantity: int) -> tuple[bool, str]:
        """Add an item or increase quantity if already in cart, respecting stock limits."""
        if item.stock == 0:
            return False, f"Sorry, {item.name} is out of stock."
        if quantity <= 0:
            return False, "Quantity must be at least 1."

        existing_qty = self.get_quantity(item.code)
        combined_qty = existing_qty + quantity

        if combined_qty > item.stock:
            remaining = item.stock - existing_qty
            return (
                False,
                f"Cannot add {quantity}. Only {item.stock} in stock "
                f"({existing_qty} already in cart, {remaining} more available).",
            )

        if item.code in self.items:
            self.items[item.code].quantity = combined_qty
        else:
            self.items[item.code] = CartItem(item=item, quantity=quantity)

        return True, f"Added {quantity} x {item.name} to your cart."

    def update_quantity(self, code: str, new_quantity: int) -> tuple[bool, str]:
        """Change quantity of an existing cart line, or remove it when set to 0."""
        normalized = code.strip().upper()
        if normalized not in self.items:
            return False, "Item not found in your cart."

        entry = self.items[normalized]
        if new_quantity < 0:
            return False, "Quantity cannot be negative."
        if new_quantity == 0:
            name = entry.item.name
            del self.items[normalized]
            return True, f"Removed {name} from your cart."
        if new_quantity > entry.item.stock:
            return False, f"Only {entry.item.stock} units available in stock."

        entry.quantity = new_quantity
        return True, f"Updated {entry.item.name} quantity to {new_quantity}."

    def remove_item(self, code: str) -> tuple[bool, str]:
        """Remove a cart line completely by item code."""
        normalized = code.strip().upper()
        if normalized not in self.items:
            return False, "Item not found in your cart."
        name = self.items[normalized].item.name
        del self.items[normalized]
        return True, f"Removed {name} from your cart."

    def calculate_subtotal(self) -> float:
        """Calculate sum of all cart line totals prior to discount and GST."""
        return round(sum(entry.line_total for entry in self.items.values()), 2)

    def calculate_totals(self, discount_strategy: DiscountStrategy | None = None) -> dict[str, float]:
        """Compute subtotal, optional coupon discount, 12% GST, and grand total."""
        subtotal = self.calculate_subtotal()
        discount = discount_strategy.calculate_discount(subtotal) if discount_strategy else 0.0
        taxable_amount = round(subtotal - discount, 2)
        gst = round(taxable_amount * self.GST_RATE, 2)
        grand_total = round(taxable_amount + gst, 2)

        return {
            "subtotal": subtotal,
            "discount": discount,
            "gst": gst,
            "grand_total": grand_total,
        }

    def clear(self) -> None:
        """Remove all entries from the cart."""
        self.items.clear()