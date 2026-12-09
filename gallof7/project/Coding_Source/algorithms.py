# Gets the value to sort by. Text is made lowercase so capitals don't matter.
def get_value(item, field):
    value = getattr(item, field, "")      # field is a name like "title" or "duration"
    if isinstance(value, str):
        return value.lower()
    return value


# Quick sort, written by hand
def quick_sort(items, field):
    """Sort a list of items by one field. Average O(n log n), worst O(n^2)."""
    if len(items) <= 1:                   # an empty list or one item is already sorted
        return items
    pivot = get_value(items[0], field)    # use the first item as the pivot
    smaller = []                          # items that come before the pivot
    equal = []                            # items that tie with the pivot
    larger = []                           # items that come after the pivot
    for item in items:
        value = get_value(item, field)
        if value < pivot:
            smaller.append(item)
        elif value == pivot:
            equal.append(item)
        else:
            larger.append(item)
    # sort the two outer groups the same way, then join everything in order
    return quick_sort(smaller, field) + equal + quick_sort(larger, field)


# TEST: runs only when you run this file directly. Delete it later.
if __name__ == "__main__":
    from library import MusicLibrary
    library = MusicLibrary()
    library.load()

    print("--- by title ---")
    for item in quick_sort(library.items, "title"):
        print(item.display())

    print("--- by duration ---")
    for item in quick_sort(library.items, "duration"):
        print(item.display())

    print("--- edge cases ---")
    print(quick_sort([], "title"))                         # empty list
    print(len(quick_sort([library.items[0]], "title")))    # one item
    dupes = [library.items[0], library.items[0], library.items[1]]
    print(len(quick_sort(dupes, "title")))                 # duplicates