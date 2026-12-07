from library_manager import ItemNotFoundError

def sort_by_id(catalog):
    """sort catalog items by item_id"""
    return sorted(catalog.values(), key=lambda item: item["item_id"])

def search_by_id(catalog, item_id):
    """binary search for item by id, list must be sorted by ID before bianry search"""
    sorted_catalog = sort_by_id(catalog)
    low = 0
    high = len(sorted_catalog) - 1

    while low<= high:
        mid = (low + high) // 2

        if sorted_catalog[mid]["item_id"] == item_id:
            return sorted_catalog[mid]
        elif sorted_catalog[mid]["item_id"] < item_id:
            low = mid + 1
        else:
            high = mid - 1

        raise ItemNotFoundError("Item ID not found.")

def linear_search_title(catalog, title):
    """linear search for title substring"""

    results = []
    title = title.lower()

    for item in catalog.values():
        if title in item["title"].lower():
            results.append(item)
        if not results:
            raise ItemNotFoundError("No matching titles found.")
        return results

def linear_search_author(catalog,author):
    """linear search for author substring"""

    results = []
    author = author.lower()

    for item in catalog.values():
        if author in item["author"].lower():
            results.append(item)

        if not results:
            raise ItemNotFoundError("No matching authors found.")
        return results

# single linear search w/ one input or automatically searches title + author

# return item for item in items if  

# def another function as sort, and call inside binary (sort by id)
# def sort_by_id(catalog):
#     return sorted(catalog.values(), key=lambda x: x["item_id"])

# def binary_search_id(catalog, item_id):
#     sorted_catalog = sort_by_id(item_id)
#    low =0
#   high = len(sorted_catalog) - 1

# while low <= high:
#    mid = (low + high ) // 2
#    if sorted_catalog[mid]["item_id"] == item_id:
#        return sorted_catalog[mid]

#    elif sorted_catalog[mid]["item_id"] < item_id:
#        low = mid + 1
#    else:
#        high = mid - 1
#return None

# def linear_search_title(catalog, title):
#     results = []

#    title = title.lower()
#    for item in catalog.values():
#        if title in item["title"].lower():
#            results.append(item)
#    return results


# def linear_search_author(catalog, author):
#     results = []

#    author = author.lower()
#    for item in catalog.values():
#        if author in item["author"].lower():
#            results.append(item)
#    return results


