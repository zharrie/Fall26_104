import csv
import os

class Inventory:
  def __init__(self, filepath="inventory.csv"):
    self.filepath = filepath
    self.stock_levels = {}
    self.load_inventory()

  def load_inventory(self):
    """Loads stock levels from inventory.csv upon startup."""
    if not os.path.exists(self.filepath):
      return

    with open(self.filepath, mode="r", newline="", encoding="utf-8") as file:
      reader = csv.DictReader(file)
      for row in reader:
        sku = row["sku"]
        quantity = int(row["quantity"])
        self.stock_levels[sku] = quantity

  def save_inventory(self):
    """Persists current stock levels to inventory.csv after changes."""
    with open(self.filepath, mode="w", newline="", encoding="utf-8") as file:
      fieldnames = ["sku", "quantity"]
      writer = csv.DictWriter(file, fieldnames=fieldnames)

      writer.writeheader()
      for sku, quantity in self.stock_levels.items():
        writer.writerow({"sku": sku, "quantity": quantity})

  def stock_in(self, sku, quantity):
    """Adds stock for a given SKU and saves changes."""
    if quantity <= 0:
      raise ValueError("Stock-in quantity must be greater than zero.")

    self.stock_levels[sku] = self.stock_levels.get(sku, 0) + quantity
    self.save_inventory()

  def stock_out(self, sku, quantity):
    """Removes stock for a given SKU and saves changes."""
    if quantity <= 0:
      raise ValueError("Stock-out quantity must be greater than zero.")

    current_stock = self.stock_levels.get(sku, 0)
    if current_stock < quantity:
      raise ValueError(f"Insufficient stock for SKU {sku}. Available: {current_stock}")

    self.stock_levels[sku] = current_stock - quantity
    self.save_inventory()

  def get_level(self, sku):
    """Returns the current stock level for a given SKU."""
    return self.stock_levels.get(sku, 0)