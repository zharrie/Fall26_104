from decimal import Decimal


class Transaction:
    def __init__(self, txn_id, date, amount, category, description):
        self.txn_id = txn_id
        self.date = date
        self.amount = Decimal(amount)
        self.category = category
        self.description = description

    def balance_effect(self):
        raise NotImplementedError("Use an Income or Expense transaction.")


class Income(Transaction):
    def balance_effect(self):
        return self.amount


class Expense(Transaction):
    def balance_effect(self):
        return -self.amount