# StationeryStop — Campus Stationery Store Billing System

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Paradigm](https://img.shields.io/badge/Paradigm-Object--Oriented-green)
![Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library%20Only-lightgrey)

**StationeryStop** is a fault-tolerant, console-based billing and inventory management application built entirely with Object-Oriented Programming (OOP) principles in Python. Designed for a campus stationery counter, it replaces manual bill calculations and verbal discounts with automated stock tracking, coupon validation, GST billing, and persistent CSV storage.

---

## Table of Contents

- [Features](#features)
- [Object-Oriented Architecture](#object-oriented-architecture)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Running Locally](#running-locally)
  - [Running on Google Colab](#running-on-google-colab)
- [CSV Data Schemas](#csv-data-schemas)
- [Business & Billing Rules](#business--billing-rules)
- [Sample Console Session](#sample-console-session)

---

## Features

### Access & Security
- **Role-Based Main Menu:** Continuous menu loop supporting **Staff**, **Customer**, and **Exit** flows.
- **Staff Authentication:** Password-protected staff portal (`admin123`) allowing up to **3 attempts** before returning to the main menu.

### Staff Operations
- **Add Items:** Register new items with a unique item code, name, category (`Writing`, `Paper`, `Files`, `Desk`), unit price (`> 0`), and stock quantity (`>= 0`).
- **Update Items:** Modify the price or stock quantity of any existing item by its item code.
- **Remove Items:** Delete discontinued items after explicit confirmation.
- **Categorized Catalog View:** Displays all inventory grouped by category, flagging zero-stock items as `Out of stock`.
- **Low-Stock Alerts:** Lists all products with fewer than **5 units** remaining.
- **Sales Summary:** Aggregates `orders.csv` to display total orders placed, total sales revenue, and the **top 3 best-selling items** by quantity sold.

### Customer Operations
- **Browse & Search:** View the full categorized catalog or perform case-insensitive partial name searches (e.g., searching `"pen"` matches `"Ball Pen Pack (10)"` and `"Gel Pen Set"`).
- **Smart Shopping Cart:** Add items within available stock limits, automatically merge quantities when adding duplicate items, update item quantities, or remove items.
- **Checkout & Itemized Billing:** Validates discount coupons, assigns sequential order numbers, deducts purchased stock, persists the order, and prints a formatted receipt with 12% GST.

### Data Persistence & Robustness
- **Automatic CSV Synchronization:** Loads inventory on startup (gracefully initializing an empty catalog if `stationery.csv` is missing) and writes changes immediately to disk.
- **Crash-Proof Input Handling:** Safely catches `ValueError`, `FileNotFoundError`, blank inputs, and invalid menu selections without terminating the session.

---

## Object-Oriented Architecture

The codebase separates domain models, custom exceptions, CSV persistence, and console UI logic across dedicated classes:

| Class | Responsibility |
| :--- | :--- |
| `StationeryItem` | Models a store product (`code`, `name`, `category`, `price`, `stock`) and enforces stock/price validation rules. |
| `CartItem` | Associates a `StationeryItem` with a customer's chosen quantity and computes the line total. |
| `Cart` | Manages line items, merges duplicate additions, validates coupon rules, and calculates subtotal, discount, GST, and grand total. |
| `StationeryStore` | Handles CSV persistence (`stationery.csv`, `orders.csv`), catalog queries, low-stock filtering, order recording, and sales reporting. |
| `StationeryStopApp` | Controls console menus, staff authentication, input sanitization, and user interaction workflows. |
| `InvalidCouponError` | Custom exception inheriting from `Exception`, raised when an invalid coupon is entered or when `SAVE10` is applied to a subtotal below `₹300`. |

### OOP Principles Implemented
- **Encapsulation:** Product stock and pricing are mutated strictly through validated methods (`reduce_stock()`, `update_price()`, `update_stock()`), preventing negative inventory or zero pricing.
- **Abstraction:** `StationeryStopApp` delegates file I/O and reporting to `StationeryStore` without exposing CSV parsing details to the UI layer.
- **Composition & Aggregation:** `StationeryStore` composes `StationeryItem` instances; `Cart` composes `CartItem` entries; `StationeryStopApp` aggregates a `StationeryStore` controller.
- **Inheritance:** `InvalidCouponError` subclasses Python's built-in `Exception` for targeted error handling during checkout.
- **Polymorphism:** Overrides `__str__` across domain classes for clean console formatting.

```text
+-------------------+       aggregates       +------------------+
| StationeryStopApp | ---------------------> | StationeryStore  |
+-------------------+                        +------------------+
         |                                            |
         | creates/manages                            | composes (1..*)
         v                                            v
+-------------------+       composes         +------------------+
|       Cart        | ---------------------> |  StationeryItem  |
+-------------------+      (via CartItem)    +------------------+
```

---

## Project Structure

```text
StationeryStop/
├── stationery_stop.py   # Complete OOP application source code
├── stationery.csv       # Persistent product catalog
├── orders.csv           # Persistent log of all placed orders
└── README.md            # Project documentation
```

---

## Getting Started

### Prerequisites
- **Python 3.10+** (uses standard library modules `csv` and `collections` only — zero external dependencies).

### Running Locally

1. Clone the repository:
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/StationeryStop.git
   cd StationeryStop
   ```
2. Run the application:
   ```bash
   python stationery_stop.py
   ```

### Running on Google Colab

1. Open a new notebook in [Google Colab](https://colab.research.google.com/).
2. Create **Cell 1** to generate the initial `stationery.csv` and `orders.csv` files, and run it once.
3. Create **Cell 2**, paste the contents of `stationery_stop.py`, and run the cell to launch the interactive console prompt directly below the cell.

---

## CSV Data Schemas

### `stationery.csv`
Stores one record per inventory item:

```csv
code,name,category,price,stock
P01,Ball Pen Pack (10),Writing,60,40
P02,Gel Pen Set,Writing,90,0
N01,A4 Notebook,Paper,45,30
N02,Sticky Notes,Paper,35,4
F01,File Folder,Files,40,25
D01,Desk Organiser,Desk,350,6
```

### `orders.csv`
Appends one record per line item in every completed order:

```csv
order_no,code,name,qty,unit_price,line_total
1601,N01,A4 Notebook,3,45,135
1601,P01,Ball Pen Pack (10),1,60,60
```

---

## Business & Billing Rules

- **Staff Default Password:** `admin123` (3 login attempts max).
- **Coupon Validation:** Only **`SAVE10`** is accepted (1 per order), granting **10% off** the subtotal when the subtotal is **`₹300.00` or higher**. Any invalid code or qualifying failure raises `InvalidCouponError` and re-prompts the customer (pressing `Enter` skips the coupon).
- **Tax Calculation:** A flat **12% GST** is applied to the post-discount subtotal:
  $$\text{Grand Total} = (\text{Subtotal} - \text{Discount}) \times 1.12$$
- **Order Numbering:** Automatically increments from the highest `order_no` recorded in `orders.csv` (starting at `1601` if empty).

---

## Sample Console Session

```text
===== StationeryStop =====
1. Staff
2. Customer
3. Exit
Enter choice: 2

--- Customer Menu ---
1. View menu   2. Search   3. Add to cart
4. View cart   5. Place order   6. Back
Enter choice: 3
Item code: P02
Sorry, Gel Pen Set is out of stock.

Enter choice: 3
Item code: N01
Quantity: two
Please enter a whole number.
Quantity: 4
Added 4 x A4 Notebook to your cart.

Enter choice: 5
Coupon code (press Enter to skip): SAVE20
Invalid coupon code.
Coupon code (press Enter to skip): SAVE10
Coupon SAVE10 applied.

------ StationeryStop Bill ------
Order No: 1602
A4 Notebook            4 x  45.00       180.00
Desk Organiser         1 x 350.00       350.00
----------------------------------------------
Subtotal                                530.00
Coupon SAVE10 (10%)                     -53.00
GST (12%)                                57.24
----------------------------------------------
Grand Total                             534.24
----------------------------------------------
Thank you! Collect at counter.
```
