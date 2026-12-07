#collection logic, save/load

from pathlib import Path
from datetime import datetime, timedelta
import csv

DATA = Path(__file__).parent / "data"

def load_catalog(filename="catalog.csv"):
    file_path = DATA / filename
    catalog = {}


    try:
        with open(file_path, "r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)


            for row in reader:
                item_id = int(row["item_id"])

                row["item_id"] = item_id
                row["available"] = row["available"].strip().lower() == "true"

                if row["type"] == "Book":
                    row["page_count"] = int(row["page_count"])
                elif row["type"] == "Magazine":
                    row["issue_number"] = int(row["issue_number"])
                elif row["type"] == "DVD":
                    row["runtime"] = int(row["runtime"])

                catalog[item_id] = row

            return catalog
        
    except FileNotFoundError:
        print("Catalog file not found.")
        return {}

    except (ValueError, KeyError, TypeError):
        print("Invalid data found in CSV file.")
        return {}


def save_catalog(catalog, filename="catalog.csv"):
    file_path = DATA / filename

    DATA.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "item_id",
        "type",
        "title",
        "author",
        "genre",
        "loan_period",
        "available",
        "page_count",
        "issue_number",
        "runtime"
    ]

    try:
        with open(file_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()

            for item in catalog.values():
                writer.writerow(
                    {
                        "item_id": item["item_id"],
                        "type": item["type"],
                        "title": item["title"],
                        "author": item["author"],
                        "genre": item["genre"],
                        "loan_period": item["loan_period"],
                        "available": item["available"],
                        "page_count": item.get("page_count", ""),
                        "issue_number": item.get("issue_number", ""),
                        "runtime": item.get("runtime", "")
                    }
                )
            print("Catalog saved successfully.")

    except OSError:
        print("Could not save catalog.")


class ItemNotFoundError(Exception):
    pass

class ItemAlreadyBorrowedError(Exception):
    pass

class OverdueItemError(Exception):
    pass


# checking items out
#input of target search
#search for items
#present found items
#user input to select to check out items
#sys update to denote item checked out

def search_catalog(catalog, search_term):
    """Search for items in the catalog by title or author."""
    results = []
    search_term_lower = search_term.lower()

    for item in catalog.values():
        if (search_term_lower in item["title"].lower()) or (search_term_lower in item["author"].lower()):
            results.append(item)

    if not results:
        raise ItemNotFoundError("No matching items found.")

    return results

#add due date calculator
#add overdue flag function
    #duedate > currentdate -> overdue

def calculate_due_date(item):
    """Calculate the due date based on the loan period."""
    current_date = datetime.today()
    loan_period = int(item["loan_period"])
    due_date = current_date + timedelta(days=loan_period)
    return due_date.strftime("%Y-%m-%d")

def is_overdue(due_date):
    """Check if the item is overdue."""
    current_date = datetime.today()
    due_date_obj = datetime.strptime(due_date, "%Y-%m-%d")
    return current_date > due_date_obj

#check out function (update member history, update item availability, save changes to file)
#check in function (reverse checkout function)

def checkout_item(member, catalog, item_id):
    """Check out an item for a member."""
    if item_id not in catalog:
        raise ItemNotFoundError("Item not found in catalog.")

    item = catalog[item_id]

    if not item["available"]:
        raise ItemAlreadyBorrowedError("Item is already borrowed.")

    due_date = calculate_due_date(item)

    item["available"] = False
    member["borrowing_history"].append({
        "item_id": item_id,
        "due_date": due_date
    })

    member["borrowing_history"].append(item_id)
    save_catalog(catalog)

    print(f"{item['title']} checked out successfully")
    print(f"Due date: {due_date}")

def checkin_item(member, catalog, item_id):
    """Check in an item for a member."""
    if item_id not in catalog:
        raise ItemNotFoundError("Item not found in catalog.")

    item = catalog[item_id]

    for borrowed in member["borrowing_history"]:
        if borrowed["item_id"] == item_id:
            due_date = borrowed["due_date"]
            if is_overdue(due_date):
                raise OverdueItemError(f"Item is overdue. Due date was {due_date}.")
            break

    if item["available"]:
        raise ItemAlreadyBorrowedError("Item is not currently borrowed.")

    item["available"] = True
    member["borrowing_history"] = [record for record in member["borrowing_history"] if record["item_id"] != item_id]
    save_catalog(catalog)

    print(f"{item['title']} checked in successfully")

def check_member_overdues(member):
    """Check if a member has any overdue items."""
    overdue_items = []
    for borrowed in member["borrowing_history"]:
        if is_overdue(borrowed["due_date"]):
            raise OverdueItemError(f"Member has overdue item with ID {borrowed['item_id']}. Due date was {borrowed['due_date']}.")
    return overdue_items


#item-not-found exception (search)
#item already borrowed exception (checkout)
#overdue item exception (initial load of data, check loan and catalog)