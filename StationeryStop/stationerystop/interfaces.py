"""Abstract interfaces enforcing Dependency Inversion and Open/Closed design."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from stationerystop.models import Cart, StationeryItem


class ItemRepository(ABC):
    """Contract for persisting and retrieving stationery inventory items."""

    @abstractmethod
    def load_all(self) -> tuple[dict[str, "StationeryItem"], bool]:
        """Load all items mapped by code. Returns (items_dict, file_existed)."""

    @abstractmethod
    def save_all(self, items: dict[str, "StationeryItem"]) -> None:
        """Persist the full catalog of stationery items."""


class OrderRepository(ABC):
    """Contract for recording placed orders and querying order history."""

    @abstractmethod
    def get_next_order_number(self) -> int:
        """Return the next sequential order number."""

    @abstractmethod
    def append_order(self, order_no: int, cart: "Cart") -> None:
        """Persist all line items belonging to a completed order."""

    @abstractmethod
    def read_all_rows(self) -> list[dict[str, str]]:
        """Return all persisted order line records."""


class DiscountStrategy(ABC):
    """Open/Closed strategy contract for promotional discount rules."""

    @property
    @abstractmethod
    def code(self) -> str:
        """Return the uppercase coupon code identifier."""

    @property
    @abstractmethod
    def description(self) -> str:
        """Return a short label for receipts (e.g., 'Coupon SAVE10 (10%)')."""

    @abstractmethod
    def calculate_discount(self, subtotal: float) -> float:
        """Validate eligibility and return the discount amount for `subtotal`."""