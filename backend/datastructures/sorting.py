"""Sorting algorithms implemented from scratch: quick, merge, bubble.

Used for student listings (roll/name/section), Kruskal edge ordering,
and small-list ordering.
"""


def quick_sort(items, key=lambda x: x):
    arr = list(items)
    if len(arr) <= 1:
        return arr
    pivot = key(arr[len(arr) // 2])
    less = [x for x in arr if key(x) < pivot]
    equal = [x for x in arr if key(x) == pivot]
    greater = [x for x in arr if key(x) > pivot]
    return quick_sort(less, key) + equal + quick_sort(greater, key)


def merge_sort(items, key=lambda x: x):
    arr = list(items)
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left, right = merge_sort(arr[:mid], key), merge_sort(arr[mid:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]


def bubble_sort(items, key=lambda x: x):
    arr = list(items)
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(n - 1 - i):
            if key(arr[j]) > key(arr[j + 1]):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr
