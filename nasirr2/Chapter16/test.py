def first_occurrence(numbers, key):
    low = 0
    high = len(numbers) - 1
    results=[-1]
    while high >= low:
        mid = (high + low) // 2
        if numbers[mid] < key:
            low = mid + 1
        elif numbers[mid] > key:
            high = mid - 1
        else:
            results.append(mid)
            high = mid - 1
    return results[-1]

print("Exercise 3 - First occurrence of 3:", first_occurrence([1, 3, 3, 3, 3, 5, 8], 3))
