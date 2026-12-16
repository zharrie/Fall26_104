# collection logic, save/load
from pathlib import Path
from datetime import datetime, timedelta
import csv

# path to data folder containing catalog csv files
DATA = Path(__file__).parent / "data"

# csv column headers for catalog
FIELDNAMES = [
    "item_id", "type", "title", "author", "genre", 
    "loan_period", "available", "page_count", "issue_number", 
    "runtime"
]
# maps each media type to type-specific numeric attribute
TYPE_FIELDS = {"Book": "page_count", "Magazine": "issue_number", "DVD": "runtime"}


# load catalog data from CSV file into a dictionary
def load_catalog(filename="catalog.csv"):
    file_path = DATA / filename
    catalog = {}

    try:
        with open(file_path, "r", newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row.get("available") is None:
                    raise ValueError("Missing 'available' field in catalog.csv")

                # parse id as int and availability string as boolean
                item_id = int(row["item_id"].strip())
                row["item_id"] = item_id
                row["available"] = row["available"].strip().lower() == "true"

                # convert type-specific data (ex: page_count) to integer if present
                extra = TYPE_FIELDS.get(row["type"])
                if extra and row.get(extra):
                    row[extra] = int(row[extra])

                # store processed item using item_id as dictionary key
                catalog[item_id] = row

        return catalog

    # return empty catalog if file doesn't exist
    except FileNotFoundError:
        print("Catalog file not found.")
        return {}

    # return empty catalog if csv data is distorted
    except (ValueError, KeyError, TypeError):
        print("Invalid data found in CSV file.")
        return {}


# save catalog data from memory back to CSV file
def save_catalog(catalog, filename="catalog.csv"):
    if not catalog:
        print("Catalog is empty.")
        return

    file_path = DATA / filename

    # create data directory if it doesn't exist already
    DATA.mkdir(parents=True, exist_ok=True)

    try:
        with open(file_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
            writer.writeheader()
            for item in catalog.values():
                writer.writerow({
                    field: item.get(field, "") for field in FIELDNAMES
                })
        print("Catalog saved successfully.")
    # handles when error occurs while saving catalog
    except OSError:
        print("Could not save catalog.")

# load active loan records from loan.csv into list of dicts
def load_loans(filename="loans.csv"):
    file_path = DATA / filename
    loans = []

    if not file_path.exists():
        return loans

    try:
        with open(file_path, "r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                loans.append({
                    "member_id": row["member_id"].strip(),
                    "item_id": int(row["item_id"]),
                    "due_date": row["due_date"].strip()
                })
    except (ValueError, KeyError, OSError):
        print("Could not load borrowing history")
    return loans



# save active loan records from membery back to loans.csv
def save_loans(loans, filename="loans.csv"):
    file_path = DATA / filename
    DATA.mkdir(parents=True, exist_ok=True)
    fieldnames = ["member_id", "item_id", "due_date"]

    try:
        with open(file_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for record in loans:
                writer.writerow({
                    "member_id": record["member_id"],
                    "item_id": record["item_id"],
                    "due_date": record["due_date"]
                })
    except OSError:
        print("Could not save borrowing history.")

# custom exception, raised when item cannot be found
class ItemNotFoundError(Exception):
    pass


# custom exception, raised when item is already checked out
class ItemAlreadyBorrowedError(Exception):
    pass


# custom exception, raised when an overdue item is detected
class OverdueItemError(Exception):
    pass

# checking items out
#input of target search
#search for items
#present found items
#user input to select to check out items
#sys update to denote item checked out

# search catalog by title or author
def search_catalog(catalog, search_term):
    """ search for items in catalog by title or author"""
    results = []

    # convert search term to lowercase for case-insensitive matching
    search_term_lower = search_term.lower()

    # check each item in catalog for matching title/author
    for item in catalog.values():
        if(search_term_lower in item["title"].lower()) or (search_term_lower in item["author"].lower()):
            results.append(item)

    # raised if no matches found
    if not results:
        raise ItemNotFoundError("No matching items found.")
    return results


# add due date calculator
# add overdue flag function
# duedate > currentdate -> overdue

# calculate due date string (YYYY-MM-DD) using item's assigned loan period
def calculate_due_date(item):
    """ calculate the due date based on loan period"""
    current_date = datetime.today()

    if item["type"] == "Book":
        loan_period = 14
    elif item["type"] == "Magazine":
        loan_period = 7
    elif item["type"] == "DVD":
        loan_period = 4
    else:
        loan_period = 7

    due_date = current_date + timedelta(days=loan_period)
    return due_date.strftime("%Y-%m-%d")


# check if current date is past due date (YYYY-MM-DD)
def is_overdue(due_date):
    """ check if item is overdue"""
    current_date = datetime.today().date()
    due_date_obj = datetime.strptime(due_date, "%Y-%m-%d").date()
    return current_date > due_date_obj

#check out function (update member history, update item availability, save changes to file)
#check in function (reverse checkout function)

# check item out to member
def checkout_item(loans, catalog, item_id, member_id):
    """ checkout an item for a member"""

    # check if item exists in catalog
    if item_id not in catalog:
        raise ItemNotFoundError("Item not found in catalog.")

    item = catalog[item_id]

    # check if items available for checkout
    if not item["available"]:
        raise ItemAlreadyBorrowedError("Item is already borrowed.")

    # calculate due date for checkout
    due_date = calculate_due_date(item)

    # mark item as unavailable while its checked out
    item["available"] = False

    # add checkout record to active loans list
    loans.append({
        "member_id": member_id,
        "item_id": item_id,
        "due_date": due_date
    })

    # save changes to catalog csv file
    save_catalog(catalog)
    save_loans(loans)

    print(f"{item["title"]} checked out to Member {member_id}")
    print(f"Due date: {due_date}")


# check in item to catalog
def checkin_item(loans, catalog, item_id, member_id):
    """ checki n an item for a member"""

    # check if item exists in catalog
    if item_id not in catalog:
        raise ItemAlreadyBorrowedError("Item not found in catalog")

    item = catalog[item_id]

    matched_record = None
    # find matching loan record for this member and item
    for borrowed in loans:
        if borrowed["item_id"] == item_id and borrowed["member_id"] == member_id:
            matched_record = borrowed
            due_date = borrowed["due_date"]

            # flag overdue items before completing checkin
            if is_overdue(borrowed["due_date"]):
                raise OverdueItemError(f"Item is overdue. Due date was {borrowed["due_date"]}.")
            break


    # prevent checkin if item is already available or wasn't borrowed
    if item["available"] or matched_record is None:
        raise ItemAlreadyBorrowedError(f"Item {item_id} is not checked out to Member {member_id}")

    # resture item availability & remove from actice loans
    item["available"] = True
    loans.remove(matched_record)


    # persist change
    save_catalog(catalog)
    save_loans(loans)

    print(f"{item["title"]} checked in by Member {member_id} successfully!")


# chekc active loans and raise OverdueItemException if any are late
def check_member_overdues(loans, member_id = None):
    """ check if member has any overdue items"""
    overdue_items = []

    for borrowed in loans:
        if member_id and borrowed["member_id"] != member_id:
            continue
        if is_overdue(borrowed["due_date"]):
            raise OverdueItemError(f"Member {borrowed["member_id"]} has overdue item ID {borrowed["item_id"]}. Due date was {borrowed["due_date"]}")

    return overdue_items

#item-not-found exception (search)
#item already borrowed exception (checkout)
#overdue item exception (initial load of data, check loan and catalog)
