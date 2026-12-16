class AlertManager:
  def __init__(self, inventory, products_dict, suppliers_dict):
    self.inventory = inventory
    self.products = products_dict
    self.suppliers = suppliers_dict

  def check_low_stock(self, threshold_map=None, default_threshold=10):
    """Identifies products whose stock is at or below the threshold."""
    threshold_map = threshold_map or {}
    low_stock_items = []

    for sku, stock in self.inventory.stock_levels.items():
      limit = threshold_map.get(sku, default_threshold)
      if stock <= limit:
        low_stock_items.append({"sku": sku, "stock": stock, "threshold": limit})

    return low_stock_items

  def generate_reorder_report(self, reorder_levels=None, safety_stocks=None):
    """Reorder Quantity = Reorder Level - Stock on Hand + Safety Stock"""
    reorder_levels = reorder_levels or {}
    safety_stocks = safety_stocks or {}

    report = []

    for sku, product in self.products.items():
      stock_on_hand = self.inventory.get_level(sku)

      r_level = reorder_levels.get(sku, 15)
      s_stock = safety_stocks.get(sku, 5)

      # Trigger conditions
      is_low_stock = stock_on_hand <= r_level
      requires_attention = product.needs_attention()

      if is_low_stock or requires_attention:
        # Reorder Quantity = Reorder Level - Stock on Hand + Safety Stock
        reorder_qty = max(0, r_level - stock_on_hand + s_stock)

        supplier_code = getattr(product, "supplier_code", None)
        supplier = self.suppliers.get(supplier_code) if supplier_code else None

        if supplier:
          supplier_name = supplier.name
          lead_time = supplier.lead_time
          supplier_warning = False
        else:
          supplier_name = "WARNING: No supplier on file"
          lead_time = None
          supplier_warning = True

        # Reason string from trigger
        reasons = []
        if is_low_stock:
          reasons.append("Low Stock")
        if requires_attention:
          if hasattr(product, "exp_date"):
            reasons.append("Expiring Soon (Perishable)")
          elif hasattr(product, "months_till_warranty"):
            reasons.append("Warranty Expiring (Electronic)")
          else:
            reasons.append("Needs Attention")

        report.append({
            "sku": sku,
            "stock_on_hand": stock_on_hand,
            "reorder_quantity": reorder_qty,
            "supplier_code": supplier_code,
            "supplier_name": supplier_name,
            "lead_time": lead_time,
            "supplier_warning": supplier_warning,
            "reason": " & ".join(reasons),
        })

    return report

  def generate_inventory(self, reorder_levels=None, safety_stocks=None):
    """Return nice inventory"""
    reorder_levels = reorder_levels or {}
    safety_stocks = safety_stocks or {}

    report = []

    for sku, product in self.products.items():
      stock_on_hand = self.inventory.get_level(sku)


      supplier_code = getattr(product, "supplier_code", None)
      supplier = self.suppliers.get(supplier_code) if supplier_code else None

      if supplier:
        supplier_name = supplier.name
        lead_time = supplier.lead_time
        supplier_warning = False
      else:
        supplier_name = "WARNING: No supplier on file"
        lead_time = None
        supplier_warning = True

      report.append({
          "sku": sku,
          "stock_on_hand": stock_on_hand,
          "supplier_code": supplier_code,
          "supplier_name": supplier_name,
          "lead_time": lead_time,
          "supplier_warning": supplier_warning,
      })

    return report