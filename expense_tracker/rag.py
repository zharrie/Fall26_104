def retrieve_records(transactions, months, category, summary):
    """Retrieve matching transaction records and the Python summary."""
    records = [summary]

    for transaction in transactions:
        if transaction["date"][:7] not in months:
            continue

        if category and transaction["category"].casefold() != category.casefold():
            continue

        records.append(transaction)

    return records