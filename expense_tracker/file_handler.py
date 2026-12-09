import json
from pathlib import Path

from transactions import Expense, Income


DATA_FOLDER = Path(__file__).parent / "data"


def load_transactions():
    path = DATA_FOLDER / "transactions.json"
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"Missing file: {path.name}")
        return []
    except json.JSONDecodeError:
        print(f"Invalid JSON in {path.name}. Check the brackets and commas.")
        return []
    except PermissionError:
        print(f"Permission denied when opening {path.name}.")
        return []

    transactions = []
    transaction_types = {"income": Income, "expense": Expense}

    for record in records:
        transaction_class = transaction_types[record["type"]]
        transaction = transaction_class(
            record["txn_id"],
            record["date"],
            record["amount"],
            record["category"],
            record["description"],
        )
        transactions.append(transaction)

    return transactions


def load_budgets():
    path = DATA_FOLDER / "budgets.json"
    records = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(records, list) or any(
        not isinstance(record, dict)
        or not all(isinstance(record.get(key), str) for key in ("month", "category", "limit"))
        for record in records
    ):
        raise ValueError("budgets.json must contain a list of budget records.")

    return records


def save_budgets(records):
    path = DATA_FOLDER / "budgets.json"
    temporary_path = path.with_suffix(".tmp")
    temporary_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    temporary_path.replace(path)


def save_transactions(transactions):
    records = []

    for transaction in transactions:
        transaction_type = "income" if isinstance(transaction, Income) else "expense"
        records.append({
            "txn_id": transaction.txn_id,
            "type": transaction_type,
            "date": transaction.date,
            "amount": str(transaction.amount),
            "category": transaction.category,
            "description": transaction.description,
        })

    path = DATA_FOLDER / "transactions.json"
    temporary_path = DATA_FOLDER / "transactions.tmp"
    temporary_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    temporary_path.replace(path)