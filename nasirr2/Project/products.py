from datetime import date, datetime

class Product:
    def __init__(self, sku, name, price, supplier_code):
        self.sku = sku
        self.name = name
        self.price = float(price)
        self.supplier_code = supplier_code

    def needs_attention(self):
        """Base product attention check."""
        return False

    def to_dict(self):
        return {
            "type": "standard",
            "sku": self.sku,
            "name": self.name,
            "price": self.price,
            "supplier_code": self.supplier_code
        }


class PerishableProduct(Product):
    def __init__(self, sku, name, price, supplier_code, exp_date, days_till_expired=0):
        super().__init__(sku, name, price, supplier_code)
        self.exp_date = exp_date
        self.days_till_expired = days_till_expired

    def needs_attention(self):
        """Returns True if the item is expired or expires within 7 days."""
        if isinstance(self.exp_date, str):
            expiry = datetime.strptime(self.exp_date, "%Y-%m-%d").date()
        else:
            expiry = self.exp_date
        days_left = (expiry - date.today()).days
        self.days_till_expired = days_left
        return days_left <= 7

    def to_dict(self):
        d = super().to_dict()
        d["type"] = "perishable"
        d["exp_date"] = str(self.exp_date)
        return d


class ElectronicProduct(Product):
    def __init__(self, sku, name, price, supplier_code, warranty_months):
        super().__init__(sku, name, price, supplier_code)
        self.months_till_warranty = int(warranty_months)

    def needs_attention(self):
        """Returns True if warranty has 3 months or less remaining."""
        return self.months_till_warranty <= 3

    def to_dict(self):
        d = super().to_dict()
        d["type"] = "electronic"
        d["warranty_months"] = self.months_till_warranty
        return d