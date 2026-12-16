# auto pulls/checks for files
from library_manager import(
    load_catalog,
    save_catalog,
    load_loans,
    save_loans,
    search_catalog,
    checkout_item,
    checkin_item,
    check_member_overdues,
    ItemNotFoundError,
    ItemAlreadyBorrowedError,
    OverdueItemError
)
from search_utils import search_by_id, linear_search_title, linear_search_author
from ai_assistant import ask

# print all key-value attributs of single catalog item
def display_item(item):
    print("\n-------------------------------------------")
    for key, value in item.items():
        print(f"{key}: {value}")
    print("------------------------")

# iterate through list of catalog items and display each one
def display_items(items):
    for item in items:
        display_item(item)

# prompt user for numeric item id and show matching item
def search_id(catalog):
    try:
        item_id = int(input("Enter Item ID: "))
        item = search_by_id(catalog, item_id)
        display_item(item)
    except ValueError:
        print("Invalid input. Item ID must be numeric.")
    except ItemNotFoundError as e:
        print(e)

# prompt user for a title keyword & display all matching items
def search_title(catalog):
    try:
        title = input("Enter title keyword: ")
        results = linear_search_title(catalog, title)
        display_items(results)
    except ItemNotFoundError as e:
        print(e)

# prompt user for an author keyword & display all matching items
def search_author(catalog):
    try:
        author = input("Enter author keyword: ")
        results = linear_search_author(catalog, author)
        for item in results:
            display_items(results)
    except ItemNotFoundError as e:
        print(e)
# prompt user for keyword & search across both titles and authors
def search_all(catalog):
    try:
        term = input("Enter title or author keyword: ")
        results = search_catalog(catalog, term)
        display_items(results)
    except ItemNotFoundError as e:
        print(e)

# sort catalog alphabetically by title and display all items
def view_catalog(catalog):
    items = sorted(catalog.values(), key=lambda item: item["title"])
    display_items(items)

# validate member id, search for item, records the loan in loan.csv
def item_checkout(loans, catalog):
    try:
        member_id = input("Enter Member ID: ").strip()
        if not member_id:
            print("Member ID cannot be empty")
            return

        # search for matching items first so user can see item id
        term = input("Search title or author to check out: ").strip()
        results = search_catalog(catalog, term)
        display_items(results)

        item_id = int(input("Enter Item ID to check out: "))
        checkout_item(loans, catalog, item_id, member_id)
    except ValueError:
        print("Invalid input. Item ID must be numeric.")
    except(ItemNotFoundError, ItemAlreadyBorrowedError) as e:
        print(e)
# return item and update catalog/loan records
def item_checkin(loans, catalog):
    try:
        member_id = input("Enter Member ID: ").strip()
        item_id = int(input("Enter Item ID to check in: "))
        checkin_item(loans, catalog, item_id, member_id)
    except ValueError:
        print("Invalid input. Item ID must be numeric.")
    except (ItemNotFoundError, ItemAlreadyBorrowedError, OverdueItemError) as e:
        print(e)

# display all currently active loans and warn if any items are past due
def view_loans(loans, catalog):
    if not loans:
        print("No active loans.")
        return

    print("\n--- Current Borrowed Items ---")
    for record in loans:
        item_id = record["item_id"]
        title = catalog[item_id]["title"] if item_id in catalog else "Unknown Title"
        print(f"Member: {record["member_id"]} | ID: {item_id} | Title: {title} | Due Date: {record["due_date"]}")

    try:
        check_member_overdues(loans)
        print("No overdue items")
    except OverdueItemError as e:
        print(f"Warning: {e}")

# sends user query along with currently available catalog items to ai assistant
def ask_ai(catalog):
    question = input("Ask the AI Assistant: ").strip()

    if not question:
        print("Please enter a question")
        return
    # filter catalog to pass only items currently available for borrowing
    available_records = []
    for item in catalog.values():
        if item["available"]:
            available_records.append(item)

    answer, _ = ask(question, available_records)

    print("\n=== AI Assistant ===")
    print(answer)
    print("======================")

# loads data on startup, checks overdues, routes menu choices
def main():
    catalog = load_catalog()
    loans = load_loans()

    if not catalog:
        print("Warning: catalog is empty or failed to load.")

    # alert immediately on startup if any active loans are overdue
    try:
        check_member_overdues(loans)
    except OverdueItemError as e:
        print(f"Alert on startup: {e}")

    while True:
        print("\n========== LIBRARY SYSTEM ==========")
        print("1. Search by ID")
        print("2. Search by Title")
        print("3. Search by Author")
        print("4. Search Catalog (Title or Author)")
        print("5. View Catalog")
        print("6. Check Out Item")
        print("7. Check In Item")
        print("8. View My Loans & Overdues")
        print("9. AI Assistant")
        print("0. Exit")
        print("====================================")

        choice = input("Select an option: ").strip()

        if choice == "1":
            search_id(catalog)
        elif choice == "2":
            search_title(catalog)
        elif choice == "3":
            search_author(catalog)
        elif choice == "4":
            search_all(catalog)
        elif choice == "5":
            view_catalog(catalog)
        elif choice == "6":
            item_checkout(loans, catalog)
        elif choice == "7":
            item_checkin(loans, catalog)
        elif choice == "8":
            view_loans(loans, catalog)
        elif choice == "9":
            ask_ai(catalog)
        elif choice == "0":
            # persist latest catalog and loan states to CSV before exiting
            save_catalog(catalog)
            save_loans(loans)
            print("Goodbye")
            break
        else:
            print("Invalid menu choice. Try again.")


if __name__ == "__main__":
    main()