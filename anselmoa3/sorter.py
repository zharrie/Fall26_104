def merge_sort(students, key):
    if len(students) <= 1:
        return students

    middle = len(students) // 2

    left = merge_sort(students[:middle], key)
    right = merge_sort(students[middle:], key)

    return merge(left, right, key)


def merge (left, right, key):
    result = []

    left_index = 0
    right_index = 0

    while left_index < len(left) and right_index < len(right):
        if key(left[left_index]) <= key(right[right_index]):
            result.append(left[left_index])
            left_index += 1
        else:
            result.append(right[right_index])
            right_index += 1

    while left_index < len(right):
        result.append(right[right_index])
        right_index += 1

    return result

def sort_by_gpa(students):
    return merge_sort(
        students,
        lambda student: student.compute_gpa()
    )

def sort_by_name(students):
    return merge_sort(
        students,
        lambda student: student.name.lower()
    )

def sort_by_id(students):
    return merge_sort(
        students,
        lambda student: student.student_id
    )