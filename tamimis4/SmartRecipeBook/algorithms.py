def merge_sort(items, key):
    """Time complexity: 0(n log n),"""
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return merge(left, right, key)
def merge(left, right, key):
    result = []
    i = 0
    j = 0 
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1 
        else: 
            result.append(right[j])
            j += 1 
    result.extend(left[i:])
    result.extend(right[j:])
    return result 
def binary_search(items, target, key):
    low = 0
    high = len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        value = key(items[mid])
        if value == target:
            return items[mid]
        elif value < target:
            low = mid + 1 
        else: 
            high = mid - 1 
    return None

def ingredient_match(recipe, available): 
    names = set()
    for ingredient in recipe.ingredients:
        names.add(ingredient.name.lower())
    available = set(available)
    if not names:
        return 0
    return len(names & available) / len(names)
 
def rank_recipes(recipes, available):
    return merge_sort(recipes, 
                      lambda r: -ingredient_match(r, available))