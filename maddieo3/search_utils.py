from library_manager import ItemNotFoundError

# sort catalog items by item_id (stored as strings)
def sort_by_id(catalog):
    """sort catalog items by item_id"""
    return sorted(catalog.values(), key=lambda item: item["item_id"])


# binary search for item using item_id
def search_by_id(catalog, item_id):
    """binary search for item by id, list must be sorted by ID before bianry search"""
    
    #create sorted list for binary searching
    sorted_catalog = sort_by_id(catalog)

    #set start & end search positions
    low = 0
    high = len(sorted_catalog) - 1

    # continue searching while range is valid
    while low <= high:
        # find middle
        mid = (low + high) // 2

        # item is found
        if sorted_catalog[mid]["item_id"] == item_id:
            return sorted_catalog[mid]

        # search upper half
        elif sorted_catalog[mid]["item_id"] < item_id:
            low = mid + 1

        # search lower half
        else:
            high = mid - 1

    # item not found
    raise ItemNotFoundError("Item ID not found.")

# linear search for title containing a substring
def linear_search_title(catalog, title):
    """linear search for title substring"""

    results = []

    # makes search case-insensitive
    title = title.lower()

    # check each item in catalog
    for item in catalog.values():
        if title in item["title"].lower():
            results.append(item)

        # no matches found
    if not results:
        raise ItemNotFoundError("No matching titles found.")
    return results

# linear search for authors containing a substring
def linear_search_author(catalog, author):
    """linear search for author substring"""

    results = []

    #makes search case-insensitive
    author = author.lower()

    # check each item in catalog
    for item in catalog.values():
        if author in item["author"].lower():
            results.append(item)

    # no matches found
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


