def merge_sort(movies):
    """Sort movies by year in O(n log n) time."""

    if len(movies) <= 1:
        return movies

    middle = len(movies) // 2

    left = merge_sort(movies[:middle])
    right = merge_sort(movies[middle:])

    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):

        if left[i].year <= right[j].year:
            result.append(left[i])
            i += 1

        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result
