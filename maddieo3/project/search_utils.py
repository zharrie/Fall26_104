from library_manager import ItemNotFoundError, ItemAlreadyBorrowedError, OverdueItemError

def search_by_id():
    """Search for an item by its ID."""
    pass

def linear_search_title():
    """Search for items by title."""
    pass

def linear_search_author():
    """Search for items by author."""
    pass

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