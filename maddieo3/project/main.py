# auto pulls/checks for files
from library_manager import load_catalog, ItemNotFoundError
from search_utils import search_by_id, linear_search_title, linear_search_author
from ai_assistant import ask


def display_item(item):
    print("\n-------------------------------------------")
    for key, value in item.items():
        print(f"{key}: {value}")
    print("------------------------")


def display_items(items):
    for item in items:
        display_item(item)


def search_id(catalog):
    try:
        item_id = int(input("Enter Item ID: "))
        item = search_by_id(catalog, item_id)
        display_item(item)
    except ValueError:
        print("Invalid input. Item ID must be numeric.")
    except ItemNotFoundError as e:
        print(e)


def search_title(catalog):
    try:
        title = input("Enter title keyword: ")
        results = linear_search_title(catalog, title)
        display_items(results)
    except ItemNotFoundError as e:
        print(e)


def search_author(catalog):
    try:
        author = input("Enter author keyword: ")
        results = linear_search_author(catalog, author)
        for item in results:
            display_items(results)
    except ItemNotFoundError as e:
        print(e)


def view_catalog(catalog):
    items = sorted(catalog.values(), key=lambda item: item["title"])
    display_items(items)


def ask_ai(catalog):
    question = input("Ask the AI Assistant: ").strip()

    if not question:
        print("Please enter a question")
        return

    available_records = []
    for item in catalog.values():
        if item["available"]:
            available_records.append(item)

    answer, _ = ask(question, available_records)

    print("\n=== AI Assistant ===")
    print(answer)
    print("======================")


def main():
    catalog = load_catalog()

    if not catalog:
        print("Warning: catalog is empty or failed to load.")

    while True:
        print("\n========== LIBRARY SYSTEM ==========")
        print("1. Search by ID")
        print("2. Search by Title")
        print("3. Search by Author")
        print("4. View Catalog")
        print("5. AI Assistant")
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
            view_catalog(catalog)
        elif choice == "5":
            ask_ai(catalog)
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid menu choice. Try again.")


if __name__ == "__main__":
    main()