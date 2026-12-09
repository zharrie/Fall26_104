# collection logic, save/load
from pathlib import Path
from datetime import datetime, timedelta
import csv

# path to data folder containing catalog csv files
DATA = Path(__file__).parent / "data"


# load catalog data from CSV file into a dictionary
def load_catalog(filename="catalog.csv"):
    file_path = DATA / filename
    catalog = {}

    try:
        with open(file_path, "r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)

            # process each catalog item from csv file
            for row in reader:
                # convert item_id from string -> int for easier lookup
                item_id = int(row["item_id"])
                row["item_id"] = item_id

                # convert available status from csv text -> Bool
                available = row.get("available")
                if available is None:
                    raise ValueError("Missing 'available' field in catalog.csv")

                row["available"] = available.strip().lower() == "true"

                # convert item_specific values -> ints based on item type
                if row["type"] == "Book":
                    row["page_count"] = int(row["page_count"])
                elif row["type"] == "Magazine":
                    row["issue_number"] = int(row["issue_number"])
                elif row["type"] == "DVD":
                    row["runtime"] = int(row["runtime"])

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
    file_path = DATA / filename

    # create data directory if it doesn't exist already
    DATA.mkdir(parents=True, exist_ok=True)

    # define order of columns written to csv file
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
        "runtime",
    ]

    try:
        with open(file_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            # write csv column header
            writer.writeheader()

            # write each catalog item as row in csv file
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
                        "runtime": item.get("runtime", ""),
                    }
                )
        print("Catalog saved successfully.")
    # handles when error occurs while saving catalog
    except OSError:
        print("Could not save catalog.")


# custom exception, raised when item cannot be found
class ItemNotFoundError(Exception):
    pass


# custom exception, raised when item is already checked out
class ItemAlreadyBorrowedError(Exception):
    pass


# custom exception, raised when an overdue item is detected
class OverdueItemError(Exception):
    pass