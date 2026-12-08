"""Presentation layer handling console menus, input sanitization, and bill printing."""

from stationerystop.exceptions import InvalidCouponError
from stationerystop.interfaces import DiscountStrategy
from stationerystop.models import Cart, StationeryItem
from stationerystop.services import CouponService, StationeryStore


class ConsoleInputHelper:
    """Reusable input utilities guaranteeing crash-free terminal prompts (FR15)."""

    @staticmethod
    def prompt_non_empty(prompt: str) -> str:
        """Repeatedly prompt until non-whitespace text is entered."""
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("Input cannot be blank. Please try again.")

    @staticmethod
    def prompt_int(prompt: str, min_val: int | None = None) -> int:
        """Safely parse a whole number without crashing on ValueError."""
        while True:
            raw = input(prompt).strip()
            try:
                value = int(raw)
                if min_val is not None and value < min_val:
                    print(f"Please enter a whole number >= {min_val}.")
                    continue
                return value
            except ValueError:
                print("Please enter a whole number.")

    @staticmethod
    def prompt_float(prompt: str, min_exclusive: float | None = None) -> float:
        """Safely parse a decimal number without crashing on ValueError."""
        while True:
            raw = input(prompt).strip()
            try:
                value = float(raw)
                if min_exclusive is not None and value <= min_exclusive:
                    print(f"Please enter a number greater than {min_exclusive}.")
                    continue
                return value
            except ValueError:
                print("Please enter a valid number.")


class StationeryStopApp:
    """Console UI controller dispatching Staff and Customer workflows."""

    STAFF_PASSWORD = "admin123"
    MAX_LOGIN_ATTEMPTS = 3

    def __init__(self, store: StationeryStore, coupon_service: CouponService):
        """Inject store and coupon services into the presentation controller."""
        self.store = store
        self.coupon_service = coupon_service
        self.io = ConsoleInputHelper()

    def run(self) -> None:
        """Run the top-level menu loop until Exit is selected."""
        actions = {
            "1": self._handle_staff_login,
            "2": self._customer_menu,
        }

        while True:
            print("\n===== StationeryStop =====")
            print("1. Staff")
            print("2. Customer")
            print("3. Exit")
            choice = input("Enter choice: ").strip()

            if choice == "3":
                print("Thank you for using StationeryStop. Goodbye!")
                break
            if choice in actions:
                actions[choice]()
            else:
                print("Invalid option. Please choose 1, 2, or 3.")

    def _handle_staff_login(self) -> None:
        """Enforce 3-attempt password gate before opening the staff menu."""
        for attempt in range(1, self.MAX_LOGIN_ATTEMPTS + 1):
            pwd = input(f"Enter staff password (Attempt {attempt}/{self.MAX_LOGIN_ATTEMPTS}): ").strip()
            if pwd == self.STAFF_PASSWORD:
                print("Access granted.")
                self._staff_menu()
                return
            print("Incorrect password.")
        print("Maximum attempts reached. Returning to main menu.")

    # --- Staff Menu Handlers ---

    def _staff_menu(self) -> None:
        """Display and route staff operations."""
        actions = {
            "1": self._staff_add_item,
            "2": self._staff_update_item,
            "3": self._staff_remove_item,
            "4": self._display_catalog,
            "5": self._staff_low_stock,
            "6": self._staff_sales_summary,
        }

        while True:
            print("\n--- Staff Menu ---")
            print("1. Add item   2. Update item   3. Remove item")
            print("4. View all items   5. Low stock (<5)   6. Sales summary   7. Back")
            choice = input("Enter choice: ").strip()

            if choice == "7":
                break
            if choice in actions:
                actions[choice]()
            else:
                print("Invalid choice. Please select a number between 1 and 7.")

    def _staff_add_item(self) -> None:
        """Collect validated item fields and add to store catalog."""
        code = self.io.prompt_non_empty("Item code: ").upper()
        if self.store.get_item(code):
            print(f"Error: Item code '{code}' already exists.")
            return

        name = self.io.prompt_non_empty("Item name: ")
        valid_cats = StationeryItem.VALID_CATEGORIES
        while True:
            category = self.io.prompt_non_empty(f"Category {valid_cats}: ").title()
            if category in valid_cats:
                break
            print(f"Invalid category. Choose from: {', '.join(valid_cats)}.")

        price = self.io.prompt_float("Unit price (Rs.): ", min_exclusive=0)
        stock = self.io.prompt_int("Initial stock quantity: ", min_val=0)

        item = StationeryItem(code, name, category, price, stock)
        self.store.add_item(item)
        print(f"Item '{item.name}' ({item.code}) added successfully.")

    def _staff_update_item(self) -> None:
        """Update price or stock for an existing item."""
        code = self.io.prompt_non_empty("Enter item code to update: ").upper()
        item = self.store.get_item(code)
        if not item:
            print(f"No item found with code '{code}'.")
            return

        print(f"Selected: {item}")
        print("1. Update Price   2. Update Stock   3. Cancel")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            new_price = self.io.prompt_float("Enter new price (Rs.): ", min_exclusive=0)
            self.store.update_item_price(code, new_price)
            print("Price updated successfully.")
        elif choice == "2":
            new_stock = self.io.prompt_int("Enter new stock quantity: ", min_val=0)
            self.store.update_item_stock(code, new_stock)
            print("Stock updated successfully.")
        elif choice == "3":
            print("Update cancelled.")
        else:
            print("Invalid choice.")

    def _staff_remove_item(self) -> None:
        """Confirm and delete an item from inventory."""
        code = self.io.prompt_non_empty("Enter item code to remove: ").upper()
        item = self.store.get_item(code)
        if not item:
            print(f"No item found with code '{code}'.")
            return

        confirm = input(f"Confirm removal of '{item.name}' ({item.code})? (y/n): ").strip().lower()
        if confirm in ("y", "yes"):
            self.store.remove_item(code)
            print(f"Item '{item.name}' removed.")
        else:
            print("Deletion cancelled.")

    def _display_catalog(self) -> None:
        """Print all store items grouped by category."""
        if not self.store.items:
            print("The store catalog is currently empty.")
            return

        print("\n=== Store Catalog ===")
        for category, items in self.store.get_items_by_category().items():
            print(f"\n[{category}]")
            if not items:
                print("  (No items in this category)")
            else:
                for item in items:
                    print(f"  {item}")

    def _staff_low_stock(self) -> None:
        """Display items with stock below 5 units."""
        low_items = self.store.get_low_stock_items(threshold=5)
        print("\n=== Low Stock Items (< 5 units) ===")
        if not low_items:
            print("All items have 5 or more units in stock.")
            return
        for item in low_items:
            print(f"  {item}")

    def _staff_sales_summary(self) -> None:
        """Print order count, total revenue, and top 3 best-selling items."""
        summary = self.store.get_sales_summary()
        print("\n=== Sales Summary ===")
        print(f"Total Orders Placed : {summary['total_orders']}")
        print(f"Total Sales Revenue : Rs. {summary['total_sales']:.2f}")
        print("Top 3 Best-Selling Items (by quantity):")
        if not summary["top_items"]:
            print("  No sales recorded yet.")
        else:
            for rank, (label, qty) in enumerate(summary["top_items"], start=1):
                print(f"  {rank}. {label} - {qty} units sold")

    # --- Customer Menu Handlers ---

    def _customer_menu(self) -> None:
        """Display and route customer shopping workflows."""
        cart = Cart()
        actions = {
            "1": self._display_catalog,
            "2": self._customer_search,
            "3": lambda: self._customer_add_to_cart(cart),
            "4": lambda: self._customer_manage_cart(cart),
            "5": lambda: self._customer_place_order(cart),
        }

        while True:
            print("\n--- Customer Menu ---")
            print("1. View menu   2. Search   3. Add to cart")
            print("4. View cart   5. Place order   6. Back")
            choice = input("Enter choice: ").strip()

            if choice == "6":
                if not cart.is_empty():
                    confirm = input("Your cart has items that will be cleared. Leave anyway? (y/n): ").strip().lower()
                    if confirm not in ("y", "yes"):
                        continue
                break
            if choice in actions:
                actions[choice]()
            else:
                print("Invalid choice. Please select a number between 1 and 6.")

    def _customer_search(self) -> None:
        """Search store items by case-insensitive partial name."""
        keyword = self.io.prompt_non_empty("Search item name: ")
        matches = self.store.search_by_name(keyword)
        if not matches:
            print(f"No items found matching '{keyword}'.")
            return
        print(f"\nSearch results for '{keyword}':")
        for item in matches:
            print(f"  {item}")

    def _customer_add_to_cart(self, cart: Cart) -> None:
        """Prompt for item code and quantity, then add to cart."""
        code = self.io.prompt_non_empty("Item code: ").upper()
        item = self.store.get_item(code)
        if not item:
            print(f"Item code '{code}' not found.")
            return
        if item.stock == 0:
            print(f"Sorry, {item.name} is out of stock.")
            return

        qty = self.io.prompt_int("Quantity: ", min_val=1)
        _, message = cart.add_item(item, qty)
        print(message)

    def _customer_manage_cart(self, cart: Cart) -> None:
        """Allow viewing cart contents, updating line quantities, or removing items."""
        while True:
            print("\n--- Your Shopping Cart ---")
            if cart.is_empty():
                print("Your cart is currently empty.")
                return

            for entry in cart.items.values():
                print(f"  {entry}")
            print(f"Current Subtotal: Rs. {cart.calculate_subtotal():.2f}")

            print("\n1. Change item quantity   2. Remove item   3. Back to Customer Menu")
            choice = input("Enter choice: ").strip()

            if choice == "3":
                break
            if choice == "1":
                code = self.io.prompt_non_empty("Enter item code to update: ").upper()
                if code not in cart.items:
                    print("That item is not in your cart.")
                    continue
                new_qty = self.io.prompt_int("New quantity (0 to remove): ", min_val=0)
                _, msg = cart.update_quantity(code, new_qty)
                print(msg)
            elif choice == "2":
                code = self.io.prompt_non_empty("Enter item code to remove: ").upper()
                _, msg = cart.remove_item(code)
                print(msg)
            else:
                print("Invalid choice.")

    def _customer_place_order(self, cart: Cart) -> None:
        """Apply optional coupon (catching InvalidCouponError), persist order, and print bill."""
        if cart.is_empty():
            print("Your cart is empty. Add items before placing an order.")
            return

        strategy: DiscountStrategy | None = None
        subtotal = cart.calculate_subtotal()

        while True:
            coupon_input = input("Coupon code (press Enter to skip): ").strip()
            if coupon_input == "":
                break
            try:
                strategy = self.coupon_service.validate_and_get_strategy(coupon_input, subtotal)
                print(f"Coupon {strategy.code} applied.")
                break
            except InvalidCouponError as err:
                print(err)

        totals = cart.calculate_totals(strategy)
        try:
            order_no = self.store.place_order(cart)
        except ValueError as err:
            print(f"Order could not be placed: {err}")
            return

        self._print_bill(order_no, cart, totals, strategy)
        cart.clear()

    def _print_bill(
        self,
        order_no: int,
        cart: Cart,
        totals: dict[str, float],
        strategy: DiscountStrategy | None,
    ) -> None:
        """Render itemized checkout receipt."""
        print("\n------ StationeryStop Bill ------")
        print(f"Order No: {order_no}")
        for entry in cart.items.values():
            line_desc = f"{entry.item.name:<22} {entry.quantity} x {entry.item.price:>6.2f}"
            print(f"{line_desc:<36} {entry.line_total:>8.2f}")
        print("-" * 46)
        print(f"{'Subtotal':<36} {totals['subtotal']:>8.2f}")
        if strategy:
            print(f"{strategy.description:<36} {-totals['discount']:>8.2f}")
        print(f"{'GST (12%)':<36} {totals['gst']:>8.2f}")
        print("-" * 46)
        print(f"{'Grand Total':<36} {totals['grand_total']:>8.2f}")
        print("-" * 46)
        print("Thank you! Collect at counter.")