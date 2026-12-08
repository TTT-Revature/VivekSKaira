"""Domain-specific exceptions for StationeryStop."""


class InvalidCouponError(Exception):
    """Raised when a coupon code does not exist or fails minimum subtotal rules."""