from decimal import Decimal


class Category:
    def __init__(self, name):
        self.name = name


class Budget:
    def __init__(self, month, category, limit):
        self.month = month
        self.category = category
        self.limit = Decimal(limit)

    def remaining(self, spent):
        return self.limit - spent