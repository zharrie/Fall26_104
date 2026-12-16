from datetime import datetime
from decimal import Decimal, InvalidOperation
from reports import search_transactions, show_monthly_report
from file_handler import load_budgets, load_transactions, save_budgets, save_transactions
from transactions import Expense, Income
from ai_assistant import answer_question

class InvalidTransactionError(ValueError):
    pass


def read_transaction(transaction_class, transactions):
    date_text = input("Date (YYYY-MM-DD): ").strip()
    try:
        date = datetime.strptime(date_text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise InvalidTransactionError("Enter a valid date, such as 2026-03-27.") from None
    if date_text != date:
        raise InvalidTransactionError("Use YYYY-MM-DD for the date.")

    try:
        amount = Decimal(input("Amount: $").strip())
        if not amount.is_finite() or amount <= 0 or amount != amount.quantize(Decimal("0.01")):
            raise InvalidTransactionError("Enter a positive amount with up to two decimal places.")
    except InvalidOperation:
        raise InvalidTransactionError("Enter an amount like 25.00.") from None

    category = input("Category: ").strip()
    description = input("Description: ").strip()
    if not category or not description:
        raise InvalidTransactionError("Category and description are required.")

    existing_ids = {transaction.txn_id for transaction in transactions}
    number = len(transactions) + 1
    while f"TXN-{number:03d}" in existing_ids:
        number += 1

    return transaction_class(
        f"TXN-{number:03d}", date, amount, category, description
    )

def set_budget():
    month = input("Month (YYYY-MM): ").strip()
    try:
        parsed = datetime.strptime(month, "%Y-%m")
        if parsed.strftime("%Y-%m") != month:
            raise ValueError
    except ValueError:
        print("Enter a month like 2026-03.")
        return

    category = input("Category: ").strip()
    if not category:
        print("Enter a category name.")
        return

    try:
        limit = Decimal(input("Monthly limit: $").strip())
        if not limit.is_finite() or limit <= 0 or limit != limit.quantize(Decimal("0.01")):
            raise ValueError
    except (InvalidOperation, ValueError):
        print("Enter a positive limit with up to two decimal places.")
        return

    try:
        budgets = load_budgets()
        for budget in budgets:
            if budget["month"] == month and budget["category"].casefold() == category.casefold():
                budget["limit"] = f"{limit:.2f}"
                break
        else:
            budgets.append({
                "month": month,
                "category": category,
                "limit": f"{limit:.2f}",
            })

        save_budgets(budgets)
    except (OSError, ValueError) as error:
        print(f"Could not update budgets.json: {error}")
        return

    print(f"Saved {category} budget for {month}: ${limit:.2f}.")
def show_search(transactions):
    print("\n1. Search by description")
    print("2. Search by date range")
    print("3. Search by amount range")
    method = input("Search method: ").strip()

    try:
        if method == "1":
            query = input("Description keyword: ").strip()
            if not query:
                raise ValueError("Enter a keyword.")
            matches = search_transactions(transactions, description=query)

        elif method == "2":
            start = datetime.strptime(input("Start date (YYYY-MM-DD): ").strip(), "%Y-%m-%d")
            end = datetime.strptime(input("End date (YYYY-MM-DD): ").strip(), "%Y-%m-%d")
            if start > end:
                raise ValueError("The start date must come before or equal the end date.")
            matches = search_transactions(
                transactions, dates=(start.date().isoformat(), end.date().isoformat())
            )

        elif method == "3":
            minimum = Decimal(input("Minimum amount: $").strip())
            maximum = Decimal(input("Maximum amount: $").strip())
            if not minimum.is_finite() or not maximum.is_finite() or not (0 <= minimum <= maximum):
                raise ValueError("Enter a range with 0 <= minimum <= maximum.")
            matches = search_transactions(transactions, amounts=(minimum, maximum))

        else:
            print("Choose search method 1, 2, or 3.")
            return

    except (ValueError, InvalidOperation) as error:
        print(f"Invalid search input: {error or 'Enter a valid amount.'}")
        return

    if not matches:
        print("No matching transactions.")
        return

    for txn in matches:
        print(f"{txn.txn_id} | {txn.date} | {txn.description} | ${txn.amount:.2f}")
def main():
    transactions = load_transactions()

    while True:
        print("\nExpense Tracker")
        print("1. Add income")
        print("2. Add expense")
        print("3. Set a monthly budget")
        print("4. Show balance")
        print("5. Search transactions")
        print("6. View monthly spending report")
        print("7. Ask the AI assistant")
        print("0. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "0":
            break

        if transactions is None:
            print("Fix the transactions file and restart the program.")
            continue

        if choice == "4":
            balance = sum(
                (transaction.balance_effect() for transaction in transactions),
                Decimal("0.00"),
            )
            print(f"Loaded {len(transactions)} transactions.")
            print(f"Current balance: ${balance:.2f}")
        elif choice == "3":
            set_budget()
        elif choice == "5":
            show_search(transactions)
        elif choice in ("1", "2"):
            transaction_class = Income if choice == "1" else Expense
            try:
                transaction = read_transaction(transaction_class, transactions)
                updated_transactions = transactions + [transaction]
                save_transactions(updated_transactions)
            except InvalidTransactionError as error:
                print(error)
            except OSError as error:
                print(f"Could not save transactions: {error}")
            else:
                transactions = updated_transactions
                print(f"Saved {transaction.txn_id}.")
            
        elif choice == "6":
            month = input("Month (YYYY-MM): ").strip()
            try:
                parsed_month = datetime.strptime(month, "%Y-%m")
                if parsed_month.strftime("%Y-%m") != month:
                    raise ValueError
            except ValueError:
                print("Enter a month like 2026-03.")
            else:
                show_monthly_report(transactions, month)  
        
        elif choice == "7":
            question = input("Ask a question about your expenses: ").strip()
            if question:
                print(answer_question(question, transactions))
            else:
                print("Enter a question about your expenses.")

        else:
            print("Choose 1, 2, 3, 4, 5, 6, 7, or 0.")


if __name__ == "__main__":
    main()