class Supplier:
    def __init__(self, supplier_code, name, lead_time):
        self.supplier_code = supplier_code
        self.name = name
        self.lead_time = int(lead_time)
        self.products = []

    def add_product(self, product):
        if product not in self.products:
            self.products.append(product)

    def to_dict(self):
        return {
            "supplier_code": self.supplier_code,
            "name": self.name,
            "lead_time": self.lead_time
        }