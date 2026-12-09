def merge_sort(items, key_func=lambda x: x["sku"]):
    """
    Implements Merge Sort entirely by hand to order records (products, reports, etc.).
    
    Time Complexity: O(n log n) across best, average, and worst cases.
    Space Complexity: O(n) for auxiliary sub-lists.
    
    Args:
        items (list): The list of items to sort.
        key_func (callable): A lambda function returning the value to sort by.
        
    Returns:
        list: A new sorted list of items.
    """
    if len(items) <= 1:
        return items

    mid = len(items) // 2
    left = merge_sort(items[:mid], key_func)
    right = merge_sort(items[mid:], key_func)

    return _merge(left, right, key_func)

def _merge(left, right, key_func):
    sorted_list = []
    i = j = 0

    while i < len(left) and j < len(right):
        if key_func(left[i]) <= key_func(right[j]):
            sorted_list.append(left[i])
            i += 1
        else:
            sorted_list.append(right[j])
            j += 1

    sorted_list.extend(left[i:])
    sorted_list.extend(right[j:])
    return sorted_list