from algorithms import merge_sort
def search_transactions(transactions, *, description=None, dates=None, amounts=None):
    if description is not None:
        query = description.casefold()
        return [
            txn for txn in transactions
            if query in txn.description.casefold()
        ]

    if dates is not None:
        start, end = dates
        return [txn for txn in transactions if start <= txn.date <= end]

    if amounts is not None:
        minimum, maximum = amounts
        return [txn for txn in transactions if minimum <= txn.amount <= maximum]

    return []

def show_monthly_report(transactions, month):
    from datetime import date
    from transactions import Expense

    year, month_number = map(int, month.split("-"))
    if month_number == 1:
        previous_month = f"{year - 1:04d}-12"
    else:
        previous_month = f"{year:04d}-{month_number - 1:02d}"

    current_expenses = []
    category_totals = {}
    previous_total = 0

    for txn in transactions:
        if not isinstance(txn, Expense):
            continue

        txn_month = str(txn.date)[:7]
        if txn_month == month:
            current_expenses.append(txn)
            category = str(txn.category)
            category_totals[category] = (
                category_totals.get(category, 0) + txn.amount
            )
        elif txn_month == previous_month:
            previous_total += txn.amount

    current_total = sum(category_totals.values())

    print(f"\nMonthly spending report for {date(year, month_number, 1):%B %Y}")
    print("\nSpending by category")
    if not category_totals:
        print("No expenses for this month.")
    for category, total in sorted(category_totals.items()):
        print(f"  {category}: ${total:,.2f}")

    print(f"\nTotal spent: ${current_total:,.2f}")
    print(f"Previous month ({previous_month}): ${previous_total:,.2f}")
    print(f"Change from previous month: {current_total - previous_total:+,.2f} USD")

    print("\nLargest expenses")
    largest = merge_sort(current_expenses, key=lambda txn: -txn.amount)[:3]
    if not largest:
        print("No expenses to display.")
    for txn in largest:
        print(f"  {txn.date} | {txn.description} | ${txn.amount:,.2f}")