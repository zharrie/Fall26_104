"""A stable, handwritten merge sort used by the student menu."""
def merge_sort(items, key=lambda x: x, reverse=False):
    """Return a sorted copy; O(n log n) time, O(n) auxiliary space."""
    items = list(items)
    if len(items) < 2:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key, reverse)
    right = merge_sort(items[mid:], key, reverse)
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        take_left = key(left[i]) >= key(right[j]) if reverse else key(left[i]) <= key(right[j])
        if take_left:
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    return result + left[i:] + right[j:]
