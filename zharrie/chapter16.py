"""
==============================================================================
 CHAPTER 16 - SEARCHING AND SORTING ALGORITHMS
==============================================================================
   16.1 Linear search             16.6 Selection sort
   16.2 Binary search             16.7 Insertion sort
   16.3 Big O notation            16.8 Quicksort
   16.4 Algorithm analysis        16.9 Merge sort
   16.5 Sorting: introduction     Guide: which algorithm when? (and a race)
==============================================================================

NOTATION USED THROUGHOUT
  N          the number of elements in the list
  index      a position in a list; the first index is 0
  comparison checking two values against each other, for example 10 < 45
  [10, 13] | [14, 37, 29]
             a bar separates the sorted part (left) from the part that is
             not sorted yet (right). The bar is not an element of the list.
  N^2        N squared (N * N); written N ** 2 in Python
  log2 N     how many times N can be halved before reaching 1 (see 16.2)
  1 µs       one microsecond, a millionth of a second. Time estimates in this
             file assume 1 µs per step. They are a model for reasoning,
             not a measurement of a real computer.
"""
import random
import sys
import time
from bisect import bisect_left
from inspect import getdoc
from itertools import permutations
from math import log2


# =============================================================================
# DISPLAY HELPERS (they only format the printed output)
# =============================================================================
def heading(title):
    """Print the banner that starts a lesson."""
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def example(title):
    """Print the title of a worked example."""
    print(f"\n--- {title} ---")


def divided(values, cut):
    """Show a list with a bar before index cut: sorted part | unsorted part."""
    return f"{values[:cut]} | {values[cut:]}"


def readable_time(microseconds):
    """Turn a number of microseconds into a readable duration."""
    seconds = microseconds / 1_000_000
    units = [("years", 365 * 24 * 3600), ("days", 24 * 3600),
             ("hours", 3600), ("minutes", 60), ("s", 1)]
    for name, size in units:
        if seconds >= size:
            return f"{seconds / size:,.2f} {name}"
    if seconds >= 0.001:
        return f"{seconds * 1000:.2f} ms"
    return f"{microseconds:,.2f} µs"


# =============================================================================
# 16.1  SEARCHING AND ALGORITHMS - LINEAR SEARCH
# =============================================================================
def linear_search(numbers, key, show=False):
    """Return the index of the first element equal to key, or -1 if absent.

    show=True prints every comparison.
    """
    for i in range(len(numbers)):
        if show:
            answer = "YES" if numbers[i] == key else "no"
            print(f"  i={i}: is {numbers[i]} == {key}? {answer}")
        if numbers[i] == key:
            return i
    if show:
        print(f"  reached the end of the list: {key} is not in it")
    return -1  # not found


def linear_search_buggy(numbers, key):
    """A COMMON MISTAKE, kept on purpose: the else branch returns too early."""
    for i in range(len(numbers)):
        if numbers[i] == key:
            return i
        else:
            return -1  # BUG: gives up after checking only numbers[0]
    return -1


def lesson_16_1():
    """16.1  SEARCHING AND ALGORITHMS - LINEAR SEARCH

    KEY TERMS
      Algorithm   A finite sequence of precise steps that accomplishes a task.
                  A recipe is an algorithm; so is "find a name in a list".
      Searching   Finding WHERE a value is in a list. The value we look for is
                  the SEARCH KEY. A search returns the key's index, or a
                  special value (-1 in this chapter) meaning "not found".

    THE IDEA
      Compare the key with each element in turn, from first to last. Stop at
      the first element that equals the key. If the end of the list is
      reached, the key is not in the list.

    ANALOGY
      Looking for your keys by checking every pocket, one at a time. If they
      are in the first pocket, you are done at once. If you do not have them,
      you can only be sure after checking every pocket.

    THE METHOD
      for i in range(len(numbers)):       i = 0, 1, ..., N - 1
          if numbers[i] == key:
              return i                    found: stop immediately
      return -1                           every element was checked

    WORKED EXAMPLE - trace it by hand before running the code
      Find 7 in [5, 2, 9, 7, 1]
        i=0: 5 == 7? no     i=1: 2 == 7? no     i=2: 9 == 7? no
        i=3: 7 == 7? YES  -> return 3          (4 comparisons)

    WHY IT IS CORRECT
      It returns i only when numbers[i] == key, so a returned index is always
      right. It returns -1 only after comparing the key with EVERY element, so
      -1 means the key is truly absent. Because it scans from left to right, a
      key that appears more than once is found at its FIRST index.

    COST (counting comparisons with the key)
      Best case     1 comparison: the key is at index 0                O(1)
      Worst case    N comparisons: the key is last, or not present     O(N)
      Average case  (N + 1) / 2 comparisons, if the key is present     O(N)
                    and every position is equally likely
      At 1 µs per comparison, a worst-case search takes 1 s for 1 million
      elements, 10 s for 10 million, and 200 s (more than 3 minutes) for a
      catalog of 200 million items - for ONE search.
      Extra memory: O(1), just the loop variable.

    WHEN TO USE IT
      * The list is not sorted, and you will search it too few times for
        sorting it first to pay off (for example, just once).
      * The list is small.
      * You search by a CONDITION instead of an exact key, such as "the first
        score below 60" (Example 6).
    WHEN TO AVOID IT
      * The list is already sorted: binary search (16.2) is far faster, even
        for a single search.
      * A large unsorted list that is searched many times: sort it once, then
        use binary search.

    IN PYTHON - each of these does a linear search of a list
      key in numbers        True or False
      numbers.index(key)    index of the first match; ValueError if absent
      numbers.count(key)    how many matches; always scans the WHOLE list

    COMMON MISTAKES
      * Returning -1 in an else branch INSIDE the loop. The function then
        gives up after checking only numbers[0] (Example 5).
      * Returning numbers[i] (the value) instead of i (the position).
      * Calling numbers.index(key) when the key may be absent, without first
        checking "key in numbers" or handling the ValueError.

    CHECK YOURSELF
      a. In [6, 24, 16, 14, 5, 32, 63, 2], how many comparisons are needed to
         find 32? To find out that 11 is not there?
      b. linear_search([4, 8, 4, 1], 4) returns which index?
      c. A list has 5 elements and the key is in it. If every position is
         equally likely, what is the average number of comparisons?
      d. You will search an UNSORTED list of 2,000 names exactly once. Should
         you sort it first so that you can use binary search?
    ANSWERS
      a. 6 (32 is at index 5); 8 (every element).
      b. 0, the first match.
      c. (1 + 2 + 3 + 4 + 5) / 5 = 3.
      d. No. Sorting takes much more work than one linear search (even the
         fast sorts in this chapter are O(N log N)). Sorting pays off only when
         the list will be searched many times.
    """
    heading("16.1  SEARCHING AND ALGORITHMS - LINEAR SEARCH")

    example("Example 1: find 7 in [5, 2, 9, 7, 1] (trace it by hand first)")
    print("Result:", linear_search([5, 2, 9, 7, 1], 7, show=True))

    example("Example 2: a key that is NOT in the list (book Animation 16.1.1)")
    print("Result:", linear_search([6, 24, 16, 14, 5, 32, 63, 2], 11, show=True))

    example("Example 3: the book's program")
    numbers = [2, 4, 7, 10, 11, 32, 45, 87]
    print("NUMBERS:", numbers)
    for key in [10, 17]:
        key_index = linear_search(numbers, key)
        if key_index == -1:
            print(f"{key} was not found.")
        else:
            print(f"Found {key} at index {key_index}.")

    example("Example 4: best, worst, and average case, counted")
    # Finding the key at index i takes i + 1 comparisons (indices 0..i).
    counts = [linear_search(numbers, value) + 1 for value in numbers]
    print("Comparisons needed to find each element:", counts)
    print(f"Best case {min(counts)}, worst case {max(counts)} "
          f"(a missing key also needs {len(numbers)})")
    print(f"Average when the key is present: {sum(counts) / len(counts)}"
          f" = (N + 1) / 2 = ({len(numbers)} + 1) / 2")

    example("Example 5: a common mistake - returning -1 inside the loop")
    print("Correct version, find 7:", linear_search([5, 2, 9, 7, 1], 7))
    print("Buggy version,   find 7:", linear_search_buggy([5, 2, 9, 7, 1], 7),
          "<- wrong: it stopped after checking only the 5")

    example("Example 6: real world - an UNSORTED gradebook, searched by a condition")
    gradebook = [("Maya", 91), ("Leo", 58), ("Ava", 74), ("Sam", 49), ("Noor", 88)]
    for i in range(len(gradebook)):
        if gradebook[i][1] < 60:
            print("First student below 60:", gradebook[i], "at index", i)
            break
    # Binary search cannot answer this question: the list is not ordered by
    # score, and we test a condition (score < 60) instead of one exact key.

    example("Example 7: Python's built-in linear searches")
    data = [5, 2, 9, 7, 1, 7]
    print("data =", data)
    print("7 in data      ->", 7 in data)
    print("data.index(7)  ->", data.index(7), " (the FIRST match)")
    print("data.count(7)  ->", data.count(7), " (it scans the whole list)")
    try:
        data.index(11)
    except ValueError as error:
        print("data.index(11) -> ValueError:", error)

    example("Example 8: how long is the worst case? (model: 1 µs per comparison)")
    for n in [1_000_000, 10_000_000, 200_000_000]:
        print(f"N = {n:>11,}: up to {n:>11,} comparisons = {readable_time(n)}")


# =============================================================================
# 16.2  BINARY SEARCH
# =============================================================================
def search_window(numbers, low, high, mid):
    """Draw the window: '.' = ruled out, [x] = the middle element checked."""
    width = max(len(str(value)) for value in numbers)
    cells = []
    for index in range(len(numbers)):
        text = str(numbers[index]) if low <= index <= high else "."
        if index == mid:
            cells.append(f"[{text:>{width}}]")
        else:
            cells.append(f" {text:>{width}} ")
    return "".join(cells)


def binary_search(numbers, key, show=False):
    """Return the index of key in the SORTED list numbers, or -1 if absent.

    show=True prints the window at every step: '.' marks positions that have
    been ruled out, and [brackets] mark the middle element being checked.
    """
    low = 0
    high = len(numbers) - 1
    while high >= low:
        mid = (high + low) // 2
        if show:
            picture = search_window(numbers, low, high, mid)
            print(f"  low={low} high={high} mid={mid} |{picture}| ", end="")
        if numbers[mid] < key:
            if show:
                print(f"{numbers[mid]} < {key}: go RIGHT, low = {mid + 1}")
            low = mid + 1
        elif numbers[mid] > key:
            if show:
                print(f"{numbers[mid]} > {key}: go LEFT, high = {mid - 1}")
            high = mid - 1
        else:
            if show:
                print(f"{numbers[mid]} == {key}: FOUND at index {mid}")
            return mid
    if show:
        print(f"  low={low} > high={high}: the window is empty, "
              f"so {key} is not in the list")
    return -1  # not found


def binary_search_steps(numbers, key):
    """Return how many middle elements binary search checks before stopping."""
    low = 0
    high = len(numbers) - 1
    steps = 0
    while high >= low:
        mid = (high + low) // 2
        steps += 1
        if numbers[mid] < key:
            low = mid + 1
        elif numbers[mid] > key:
            high = mid - 1
        else:
            break
    return steps


def binary_search_buggy(numbers, key):
    """A COMMON MISTAKE, kept on purpose: 'while high > low' instead of '>='."""
    low = 0
    high = len(numbers) - 1
    while high > low:  # BUG: never checks a window of exactly one element
        mid = (high + low) // 2
        if numbers[mid] < key:
            low = mid + 1
        elif numbers[mid] > key:
            high = mid - 1
        else:
            return mid
    return -1


# CLASS EXERCISE 3 (16.2) - the first repeated value. Students complete this.
#   For [1, 3, 3, 3, 3, 5, 8], find 3. Ordinary binary search finds AN
#   occurrence, which may not be the first one (index 1). Decide by hand how
#   to keep searching LEFT after each match, then replace the TODO.
#   The worked solution is Practice problem P2.
def first_occurrence(numbers, key):
    low = 0
    high = len(numbers) - 1
    result = -1
    while high >= low:
        mid = (high + low) // 2
        if numbers[mid] < key:
            low = mid + 1
        elif numbers[mid] > key:
            high = mid - 1
        else:
            result = mid
            # TODO: keep searching LEFT instead of stopping here
            break
    return result


def lesson_16_2():
    """16.2  BINARY SEARCH

    THE IDEA
      Binary search finds a key in a SORTED list. It checks the MIDDLE element
      of the part of the list where the key could still be, and discards the
      half where the key cannot be. It repeats on the remaining half until it
      finds the key or nothing is left.

    ANALOGY
      Looking up a word in a printed dictionary: open it near the middle,
      decide "before or after this page?", and never look at the other half
      again.

    THE METHOD (the book's version)
      Indices low..high form the WINDOW: the only place the key can still be.
        low = 0, high = N - 1
        while high >= low:                       the window is not empty
            mid = (high + low) // 2              middle index (// = whole number)
            if numbers[mid] < key:   low = mid + 1    key can only be RIGHT of mid
            elif numbers[mid] > key: high = mid - 1   key can only be LEFT of mid
            else:                    return mid       found it
        return -1                                the window is empty: not found

    WORKED EXAMPLE - trace it by hand before running the code
      Find 45 in [2, 4, 7, 10, 11, 32, 45, 87]        (indices 0..7)
        low=0 high=7 mid=3:  10 < 45, go right: low = 4
        low=4 high=7 mid=5:  32 < 45, go right: low = 6
        low=6 high=7 mid=6:  45 == 45, found at index 6
      3 steps. Linear search would need 7 comparisons.

    WHY IT IS CORRECT
      The list is sorted. If numbers[mid] < key, then every element at or to
      the left of mid is also smaller than the key, so the key cannot be
      there: low = mid + 1 discards exactly those positions. The case
      numbers[mid] > key is the mirror image. So at every step, IF the key is
      in the list, it is inside the window. Each step shrinks the window, so
      the loop ends: either at the key, or with an empty window, which proves
      that the key is not in the list.

    COST - why it is called "logarithmic"
      Each step at least halves the window: 32 -> 16 -> 8 -> 4 -> 2 -> 1.
      log2 N counts how many times N can be halved before reaching 1, so
          worst case = floor(log2 N) + 1 steps
          (a step = checking one middle element; floor = round down)
          N = 8 -> 4      N = 1,000 -> 10      N = 1,000,000 -> 20
          N = 200,000,000 -> 28
      Doubling N adds only ONE step, because log2(2N) = log2(N) + 1.
      Best case O(1): the first middle element is the key.
      Worst case O(log N). Each step in the book's code can make two
      comparisons (< and then >); a constant factor of 2 does not change
      the Big O.
      At 1 µs per step, 200 million items take about 28 µs, versus up to
      200 s for linear search: roughly 7 million times faster.
      Extra memory: O(1).

    THE CATCH: THE LIST MUST BE SORTED
      On an unsorted list, binary search can miss a key that IS there, and
      no error tells you so (Example 6). Sorting costs O(N log N) with a fast
      sort, so sort first only if you will search the list many times.

    WHEN TO USE IT
      * Sorted data, or data sorted once and then searched many times.
      * "Find the boundary" questions on ordered data, such as the first
        position of a repeated value (Exercise 3) or a guessing game (P1).
    WHEN TO AVOID IT
      * Unsorted data that you search only once: use linear search.

    IN PYTHON
      The standard-library module bisect performs binary search:
          from bisect import bisect_left
          i = bisect_left(sorted_list, key)   # leftmost place key could go
          found = i < len(sorted_list) and sorted_list[i] == key

    COMMON MISTAKES
      * Searching an unsorted list: wrong answers and no error message.
      * mid = (high + low) / 2. The / operator always gives a float, and a
        list index cannot be a float: TypeError. Use //.
      * while high > low. The loop stops before checking a window of one
        element, so some keys are missed (Example 6: 87 is "not found").
      * low = mid instead of low = mid + 1. When high = low + 1, mid equals
        low, so "low = mid" changes nothing and the loop can run forever.

    CLASS EXERCISES - predict, then compare with the printed traces
      1. In [3, 8, 12, 20, 26, 38, 42, 57, 61], find 57.
         Which index is checked first? Which way does the search move?
         How many elements are checked?
      2. In [10, 15, 22, 29, 33, 40, 48], find 36.
         Predict the sequence of mid indices and the result. When the search
         stops, how do numbers[high], 36, and numbers[low] compare?
      3. In [1, 3, 3, 3, 3, 5, 8], find the FIRST 3 (complete first_occurrence
         above).
    ANSWERS
      1. Index 4 (value 26) first; then right. Mids 4, 6, 7: 3 elements
         checked. Result: index 7.
      2. Mids 3, 5, 4; result -1. It stops with low = 5 and high = 4, and
         numbers[4] = 33 < 36 < 40 = numbers[5]: low is exactly where 36 would
         be inserted to keep the list sorted (bisect_left agrees).
      3. Ordinary binary search returns index 3. After a match, record mid
         and continue LEFT with high = mid - 1. Mids 3, 1, 0 -> index 1.
    """
    heading("16.2  BINARY SEARCH")
    numbers = [2, 4, 7, 10, 11, 32, 45, 87]

    example("Example 1: find 45 (trace it by hand first)")
    print("Result:", binary_search(numbers, 45, show=True))
    print("Linear search needs", linear_search(numbers, 45) + 1,
          "comparisons for the same key.")

    example("Example 2: a key that is NOT in the list - find 5")
    print("Result:", binary_search(numbers, 5, show=True))
    print("When the window empties, low is where the key would be inserted:",
          "bisect_left(numbers, 5) =", bisect_left(numbers, 5))

    example("Example 3: the book's program")
    for key in [10, 17]:
        key_index = binary_search(numbers, key)
        if key_index == -1:
            print(f"{key} was not found.")
        else:
            print(f"Found {key} at index {key_index}.")

    example("Example 4: worst-case steps - the formula versus a measurement")
    print(f"{'N':>13} {'linear search':>14} {'binary: floor(log2 N) + 1':>27}"
          f" {'binary, measured':>17}")
    for n in [8, 16, 1_000, 1_000_000, 2_000_000, 4_000_000, 200_000_000]:
        formula = n.bit_length()  # for N >= 1 this equals floor(log2 N) + 1
        measured = "(not run)"
        if n <= 1_000:  # trying every possible key is quick for small N
            evens = list(range(0, 2 * n, 2))  # N sorted values: 0, 2, 4, ...
            measured = max(binary_search_steps(evens, key)
                           for key in range(-1, 2 * n + 1))
        print(f"{n:>13,} {n:>14,} {formula:>27} {measured:>17}")
    steps = (200_000_000).bit_length()
    print(f"200 million items: linear up to {readable_time(200_000_000)}, "
          f"binary {steps} µs -> about {200_000_000 / steps:,.0f} times faster")

    example("Example 5: real world - is this student ID on the sorted roster?")
    roster_ids = [10234, 10871, 11420, 12007, 12555, 13019, 13870, 14402, 15116]
    for student_id in [13870, 13000]:
        index = binary_search(roster_ids, student_id)
        if index == -1:
            print(f"ID {student_id}: not enrolled")
        else:
            print(f"ID {student_id}: enrolled (index {index})")
    i = bisect_left(roster_ids, 13870)
    print("Same question with the bisect module: index", i, "| found:",
          i < len(roster_ids) and roster_ids[i] == 13870)
    glossary = ["algorithm", "binary", "index", "key", "linear", "merge", "pivot"]
    print('Words work too, in alphabetical order: "merge" is at index',
          binary_search(glossary, "merge"))

    example("Example 6: common mistakes")
    print("Unsorted list [9, 2, 7, 4, 1], find 9 ->",
          binary_search([9, 2, 7, 4, 1], 9), "(but 9 IS there, at index 0)")
    print("'while high > low', find 45 ->", binary_search_buggy(numbers, 45))
    print("'while high > low', find 87 ->", binary_search_buggy(numbers, 87),
          "(wrong: 87 is at index 7)")
    try:
        numbers[(0 + 7) / 2]
    except TypeError as error:
        print("Using / instead of // for mid -> TypeError:", error)

    example("Class exercises: check your predictions")
    print("Exercise 1 - find 57")
    print("Result:", binary_search([3, 8, 12, 20, 26, 38, 42, 57, 61], 57, show=True))
    print("Exercise 2 - find 36")
    print("Result:", binary_search([10, 15, 22, 29, 33, 40, 48], 36, show=True))
    print("Exercise 3 - first_occurrence as given (the TODO is not done yet):",
          first_occurrence([1, 3, 3, 3, 3, 5, 8], 3))


# =============================================================================
# 16.3  BIG O NOTATION
# =============================================================================
def book_f(N):
    """The step count from the book's example: f(N) = 5 + 13N + 7N^2."""
    return 5 + 13 * N + 7 * N ** 2


fib_calls = 0  # counts how many times fibonacci() has been called


def fibonacci(N):                       # the book's O(c^N) example
    """Return the book's Fibonacci value for N, counting every call made."""
    global fib_calls
    fib_calls += 1
    if (1 == N) or (2 == N):
        return N
    return fibonacci(N - 1) + fibonacci(N - 2)


def lesson_16_3():
    """16.3  BIG O NOTATION

    Big O describes how an algorithm's work grows as its input gets bigger.
    It describes growth, not an exact time in seconds.

    To find Big O:
      1. Write the step count.
      2. Keep the fastest-growing term and ignore constant factors.
         5 + 13N + 7N^2 becomes O(N^2).

    Common growth rates, from slower to faster:
      O(1)       same amount of work
      O(log N)   binary search (cuts the search space in half)
      O(N)       linear search (checks each item)
      O(N log N) merge sort
      O(N^2)     nested loops over the data
      O(2^N)     recursive Fibonacci

    When N doubles, O(N) needs about twice the work and O(N^2) about
    four times the work. Exponential work grows much faster.

    Combining work:
      Separate steps add: O(N) + O(N^2) becomes O(N^2).
      Nested loops multiply: N steps inside N steps becomes O(N^2).

    Example: if 10,000 records take 2 seconds, 100,000 records might take:
      O(N): 20 seconds; O(N log N): about 25 seconds; O(N^2): 200 seconds.
    These are estimates. Big O does not include machine speed or small-input
    details, and it does not say whether we measured the best, average, or
    worst case.

    Check yourself:
      a. Simplify O(N + 9999).
      b. Simplify O(12N^2 + 6N + 1000).
      c. What is the Big O of two nested loops that each run N times?
    """
    global fib_calls
    heading("16.3  BIG O NOTATION")

    example("1. Keep the fastest-growing term")
    print("f(N) = 5 + 13N + 7N^2")
    for n in [10, 1000]:
        print(f"  N={n:>4}: f(N)={book_f(n):>10,}  (the 7N^2 part is {7 * n ** 2:>10,})")
    print("  So we keep N^2 and ignore the smaller terms and constants: O(N^2).")

    example("2. Compare how work grows")
    for n in [10, 20]:
        print(f"  N={n}: O(N) needs about {n:,} steps; O(N^2) about {n ** 2:,}.")
    print("  Doubling N roughly doubles O(N) work, but quadruples O(N^2) work.")

    example("3. Estimate a bigger job")
    small, large, seconds = 10_000, 100_000, 2
    size_increase = large / small
    print(f"  A job takes {seconds} seconds for {small:,} records.")
    print(f"  For {large:,} records:")
    print(f"    O(N):       about {seconds * size_increase:.0f} seconds")
    nlogn = (large * log2(large)) / (small * log2(small))
    print(f"    O(N log N): about {seconds * nlogn:.0f} seconds")
    print(f"    O(N^2):     about {seconds * size_increase ** 2:.0f} seconds")

    example("4. See exponential growth in recursive Fibonacci")
    previous = None
    for n in [5, 10, 15]:
        fib_calls = 0
        fibonacci(n)
        growth = ""
        if previous is not None:
            growth = f"  ({fib_calls / previous:.1f} times the previous row)"
        print(f"  N={n:>2}: {fib_calls:>5,} calls{growth}")
        previous = fib_calls
    print("  A small increase in N causes many more function calls.")


# =============================================================================
# 16.4  ALGORITHM ANALYSIS
# =============================================================================
def find_max_counted(numbers):
    """Return the largest value and count assignments/comparisons in the scan."""
    operations = 0                      # start the counter; not part of the count
    max_val = numbers[0]                # 1 counted assignment: O(1)
    operations += 1                     # record that assignment
    for num in numbers:                 # runs N times: O(N) loop iterations
        operations += 2                 # 2 operations each time: 2N total
        if num > max_val:               # comparison is included in those 2
            max_val = num               # at most N assignments: O(N)
            operations += 1             # record each assignment: at most N
    # Worst-case count: 1 + 2N + N = 1 + 3N = O(N).
    return max_val, operations          # one return: O(1)


# Small loop examples: each returns how many times its counted line runs.
def one_loop(N):
    count = 0                           # O(1), once
    for i in range(N):                  # N iterations
        count += 1                      # O(1) each, N times
    return count                        # O(1), once
    # N increments plus constant setup and return: O(N).


def two_loops_in_a_row(N):
    count = 0                           # O(1), once
    for i in range(N):                  # N iterations
        count += 1                      # N operations
    for j in range(N):                  # another N iterations
        count += 1                      # another N operations
    # N + N = 2N counted increments; drop the constant 2: O(N).
    return count                        # O(1), once


def loop_with_fixed_inner_loop(N):
    count = 0                           # O(1), once
    for i in range(N):                  # N iterations
        for j in range(10):             # 10 iterations each time
            count += 1                  # 10N operations total
    # N * 10 = 10N increments; 10 is constant, so O(N).
    return count                        # O(1), once


def halving_loop(N):
    count = 0                           # O(1), once
    while N > 0:
        N = N // 2                      # halves N; about log2(N) repetitions
        count += 1                      # O(1) each repetition
    # About log2(N) increments: O(log N).
    return count                        # O(1), once


def nested_loops(N):
    count = 0                           # O(1), once
    for i in range(N):                  # N iterations
        for j in range(N):              # N iterations for each outer one
            count += 1                  # N * N = N^2 operations
    # N * N = N^2 increments: O(N^2).
    return count                        # O(1), once


def triangle_loops(N):
    count = 0                           # O(1), once
    for i in range(N):
        for j in range(i + 1, N):       # N-1, N-2, ..., 1 iterations
            count += 1                  # one operation each inner iteration
    # (N-1) + ... + 1 = N(N-1)/2; keep N^2: O(N^2).
    return count                        # O(1), once


def has_duplicate_pairs(ids):
    """Check ID pairs; worst case O(N^2), best case O(1)."""
    for i in range(len(ids)):           # up to N choices for first ID
        for j in range(i + 1, len(ids)):  # N-1, N-2, ..., 1 partners
            if ids[i] == ids[j]:        # one O(1) comparison per pair
                return True             # can stop early: best case O(1)
    # Worst case: (N-1) + ... + 1 = N(N-1)/2 = O(N^2).
    return False                        # worst case checks all pairs


def has_duplicate_sorted(ids):
    """Sort a copy and check neighbours: O(N log N) time, O(N) extra space."""
    ordered = sorted(ids)               # O(N log N) time, O(N) extra space
    for i in range(len(ordered) - 1):   # at most N comparisons: O(N)
        if ordered[i] == ordered[i + 1]:  # O(1) check, at most N times
            return True                   # early return does not change worst case
    # Total: O(N log N) + O(N) = O(N log N).
    return False


def lesson_16_4():
    """16.4  ALGORITHM ANALYSIS

    Algorithm analysis counts how the work changes as input size N grows.
    Count simple operations, count how often loops repeat, then simplify the
    result using Big O (16.3). To simplify, ignore constant factors and keep
    the fastest-growing term. For example, 1 + 3N -> 3N -> O(N).

    Quick loop patterns:
      one loop over N items             O(N)
      two loops one after another       O(N)
      N steps inside N steps            O(N^2)
      halve N each time                 O(log N)
      inner loop gets shorter each time O(N^2)

    Inputs of the same size may take different amounts of work. The best
    case is the least work; the worst case is the most; the average case is
    expected work for typical inputs. State which case you are describing.

    Doubling N is a useful check: linear work grows about 2x; quadratic work
    about 4x. This suggests the Big O, but examining the code confirms it.

    Space complexity describes extra memory: for example, merge sort uses
    O(N) extra space, while a simple search uses O(1).

    Practice: What is the Big O?
      a. Two nested loops, each running N times.
      b. A loop that doubles i until i reaches N.
      c. Sort with merge sort, then scan once.
    Answers: a. O(N^2)   b. O(log N)   c. O(N log N)
    """
    heading("16.4  ALGORITHM ANALYSIS")

    example("1. Best and worst cases for finding the largest value")
    inputs = [("increasing (worst case)", [1, 2, 3, 4, 5, 6, 7, 8]),
              ("decreasing (best case)", [8, 7, 6, 5, 4, 3, 2, 1]),
              ("mixed", [4, 8, 1, 6, 3, 7, 2, 5])]
    for label, values in inputs:
        largest, operations = find_max_counted(values)
        print(f"  {label:<27} max={largest}, {operations} operations")
    print("  Increasing input: 1 setup + 8 x 2 per-item operations + 7 new maxima = 24.")
    print("  Worst case: at most 1 + 3N operations.")
    print("  Simplify: 1 + 3N -> 3N -> N -> O(N) (ignore 1 and 3).")

    example("2. Recognize common loop patterns")
    patterns = [
        ("one loop", one_loop, "N -> O(N)"),
        ("two loops in sequence", two_loops_in_a_row, "N + N = 2N; drop 2 -> O(N)"),
        ("fixed inner loop (10)", loop_with_fixed_inner_loop, "10N; drop 10 -> O(N)"),
        ("halving loop", halving_loop, "about log2 N -> O(log N)"),
        ("nested loops", nested_loops, "N x N = N^2 -> O(N^2)"),
        ("shorter inner loop", triangle_loops,
         "N(N - 1)/2 = (N^2 - N)/2; keep N^2 -> O(N^2)"),
    ]
    print("  Counts show the loop repetitions; the formula shows the Big O steps:")
    for name, count_work, analysis in patterns:
        print(f"  {name}: {count_work(10)} times at N=10; {count_work(20)} at N=20")
        print(f"    {analysis}")

    example("3. Compare two ways to find duplicate student IDs")
    print("  Check every pair: N(N - 1)/2 = (N^2 - N)/2 -> O(N^2)")
    print("  Sort and scan: O(N log N) + O(N); sorting grows faster -> O(N log N)")
    rng = random.Random(16)              # fixed seed: the same IDs every run
    previous = None
    for n in [1000, 2000, 4000]:
        ids = rng.sample(range(10_000_000), n)   # all different: A's worst case
        start = time.perf_counter()
        has_duplicate_pairs(ids)
        a = time.perf_counter() - start
        start = time.perf_counter()
        has_duplicate_sorted(ids)
        b = time.perf_counter() - start
        growth = "" if previous is None else f" (pair-check x{a / previous:.1f})"
        print(f"  N={n:>4}: pairs {n * (n - 1) // 2:>9,}; "
              f"pair-check {a * 1000:6.1f} ms, sort-and-scan {b * 1000:5.2f} ms{growth}")
        previous = a
    print("  Times vary by computer; use the operation counts to compare growth.")


# =============================================================================
# 16.5  SORTING: INTRODUCTION
# =============================================================================
def is_sorted(values, descending=False):
    """Return True if values are in ascending order (or descending order)."""
    for i in range(len(values) - 1):
        if descending and values[i] < values[i + 1]:
            return False
        if not descending and values[i] > values[i + 1]:
            return False
    return True


def score_of(record):
    """Sort key for a (name, score) record: its score."""
    return record[1]


def lesson_16_5():
    """16.5  SORTING: INTRODUCTION

    WHAT SORTING MEANS
      Sorting rearranges the elements of a list into ascending (increasing) or
      descending (decreasing) order:
          [17, 3, 44, 6, 9]  ->  [3, 6, 9, 17, 44]
      With repeated values, ascending means each element is <= the next one:
      [2, 5, 5, 8] is in ascending order. A correct sort keeps EVERY element,
      including repeats; it changes only their order.

    WHY SORT?
      * Binary search needs it: O(log N) searches instead of O(N).
      * Equal values end up next to each other, so repeats are easy to find.
      * Ranking: the top 10, leaderboards, the median, the minimum and maximum.
      * Readable output: alphabetical rosters, transactions in date order.

    HOW A PROGRAM SORTS
      A program cannot "see" the whole list at once the way you can. It
      COMPARES two elements at a time and MOVES elements (often by swapping
      two of them) when they are out of order. Each sorting algorithm in this
      chapter is a different plan for which pairs to compare and what to move:
          16.6 Selection sort   repeatedly SELECT the smallest remaining value
          16.7 Insertion sort   INSERT each value into an already sorted part
          16.8 Quicksort        PARTITION around a pivot value, then repeat
          16.9 Merge sort       sort each half, then MERGE the two halves

    TWO PROPERTIES WE TRACK FOR EVERY SORT
      In place  The sort rearranges the list's own elements and never builds
                a second copy of the list. Selection and insertion sort need
                only a few extra variables. Quicksort also needs some memory
                to keep track of its unfinished recursive calls (16.8). Merge
                sort is NOT in place: it builds temporary lists (16.9).
      Stable    Elements with EQUAL keys keep their original relative order.
                Example: sort these (name, score) records by score:
                    [("Ana", 88), ("Ben", 95), ("Cai", 72), ("Eli", 88)]
                A stable sort gives Cai 72, Ana 88, Eli 88, Ben 95: Ana stays
                before Eli. An unstable sort may put Eli before Ana.
                Stability matters when records are sorted by one field after
                another (for example by name, then by score).

    SORTING IN PYTHON
      my_list.sort()     rearranges my_list itself and returns None
      sorted(my_list)    returns a NEW sorted list; my_list is unchanged
      reverse=True       descending order (both accept it)
      key=function       sort by a computed value, for example key=str.lower
      Python's sort is guaranteed to be stable (Example 5).

    COMMON MISTAKES
      * scores = scores.sort() sets scores to None, because sort() changes the
        list itself and returns None. Write scores.sort() on its own line.
      * Text is compared character by character, using character codes. The
        uppercase letters A-Z all come before the lowercase letters a-z, so
        "Cherry" < "apple". Use key=str.lower to ignore case.
      * Numbers stored as text sort as text: "10" < "9", because "1" < "9".
        Use key=int to sort them by numeric value (the elements stay text),
        or convert them with int() when you read them. This often happens
        with data read from a file or a spreadsheet.

    """
    heading("16.5  SORTING: INTRODUCTION")

    example("Example 1: the basic move of most sorts - swapping two values")
    a, b = 3, 9
    temp = a            # book style: use a temporary variable
    a = b
    b = temp
    print("after swap:", a, b)
    a, b = b, a         # Python shortcut, same result
    print("swap again:", a, b)
    numbers = [17, 3, 44]
    numbers[0], numbers[1] = numbers[1], numbers[0]
    print("swap numbers[0] and numbers[1] in [17, 3, 44]:", numbers)

    example("Example 2: is it sorted? (book activity 16.5.2, checked by code)")
    lists = [([3, 9, 44, 18, 76], False),
             ([20, 15, 10, 5, 0], True),
             ([99.87, 99.02, 67.93, 44.10], True),
             (["F", "D", "C", "B", "A"], True),
             (["chopsticks", "forks", "knives", "spork"], False),
             (["great", "greater", "greatest"], False)]
    for values, descending in lists:
        order = "descending" if descending else "ascending"
        print(f"  {str(values):<44} {order}? {is_sorted(values, descending)}")

    example("Example 3: what sorting makes easy")
    scores = [72, 95, 88, 61, 95, 79, 84, 58, 90]
    ordered = sorted(scores)
    print("scores:", scores)
    print("sorted:", ordered)
    print("lowest and highest:", ordered[0], ordered[-1])
    print("top 3: ", sorted(scores, reverse=True)[:3])
    print("median:", ordered[len(ordered) // 2], "(the middle of 9 sorted values)")
    for i in range(len(ordered) - 1):
        if ordered[i] == ordered[i + 1]:
            print("a repeated score sits next to its twin:", ordered[i])
    print("index of 84 by binary search:", binary_search(ordered, 84))

    example("Example 4: sort() changes the list; sorted() makes a new one")
    original = [17, 3, 44, 6, 9]
    new_list = sorted(original)
    print("sorted(original) returns", new_list, "| original is still", original)
    result = original.sort()
    print("original.sort() returns", result, "| original is now", original)

    example("Example 5: stability - equal scores keep their original order")
    records = [("Ana", 88), ("Ben", 95), ("Cai", 72), ("Dee", 95), ("Eli", 88)]
    print("records:            ", records)
    print("sorted by score:    ", sorted(records, key=score_of))
    print("highest score first:", sorted(records, key=score_of, reverse=True))
    print("Ana stays before Eli (both 88), and Ben before Dee (both 95).")

    example("Example 6: common mistakes")
    scores = [72, 95, 88]
    scores = scores.sort()
    print("after scores = scores.sort(), scores is", scores)
    words = ["banana", "apple", "Cherry"]
    print("sorted(words)                ->", sorted(words), " uppercase first")
    print("sorted(words, key=str.lower) ->", sorted(words, key=str.lower))
    print("character codes: ord('C') =", ord("C"), " ord('a') =", ord("a"))
    text_numbers = ["10", "9", "100", "25"]
    print("sorted(text_numbers)          ->", sorted(text_numbers), " compared as text")
    print("sorted(text_numbers, key=int) ->", sorted(text_numbers, key=int))


# =============================================================================
# 16.6  SELECTION SORT
# =============================================================================
def selection_sort(numbers, show=False):            # O(1) call setup; Figure 16.6.1
    """Sort numbers in place, smallest first. Return the comparison count.

    With show=False, the core sort does N-1 passes. Their scans total
    (N-1) + ... + 1 = N(N-1)/2 comparisons, so time is O(N^2).
    show=True adds trace copying and printing, also O(N^2) overall.
    """
    comparisons = 0                 # O(1) setup
    for i in range(len(numbers) - 1):  # O(1) per pass; N-1 passes -> O(N)
        unsorted_part = numbers[i:] if show else None  # O(1) off; O(N-i) if shown
        # Find index of smallest remaining element
        index_smallest = i          # O(1) each pass
        for j in range(i + 1, len(numbers)):  # O(1) per check; N-i-1 checks
            comparisons += 1        # O(1) per check
            if numbers[j] < numbers[index_smallest]:  # O(1) comparison
                index_smallest = j  # O(1), at most once per check
        if show:                    # O(1) check each pass; trace-only work
            if index_smallest == i:  # O(1) comparison
                action = "already in place"  # O(1) assignment
            else:                   # O(1) branch
                action = f"swap {numbers[i]} and {numbers[index_smallest]}"  # O(1)
        # Swap numbers[i] and numbers[index_smallest]
        temp = numbers[i]           # 3 swap assignments: O(1) per pass
        numbers[i] = numbers[index_smallest]  # O(1) assignment
        numbers[index_smallest] = temp  # O(1) assignment
        if show:                    # O(1) check each pass
            print(f"  i={i}: smallest of {unsorted_part} is {numbers[i]}: {action}")  # O(N) format/output
            print(f"       -> {divided(numbers, i + 1)}")  # O(N) slice/format/output
    # Total: N(N-1)/2 comparisons + O(N) swaps = O(N^2).
    return comparisons              # O(1)


def selection_sort_pairs(times, names):
    """Selection sort on times. Each swap is repeated in names, so every name
    stays with its own time (the two lists are 'parallel')."""
    for i in range(len(times) - 1):
        index_smallest = i
        for j in range(i + 1, len(times)):
            if times[j] < times[index_smallest]:
                index_smallest = j
        times[i], times[index_smallest] = times[index_smallest], times[i]
        names[i], names[index_smallest] = names[index_smallest], names[i]


def selection_sort_buggy(numbers):
    """A COMMON MISTAKE, kept on purpose: the inner loop starts at 0."""
    for i in range(len(numbers) - 1):
        index_smallest = i
        for j in range(0, len(numbers)):    # BUG: should be range(i + 1, ...)
            if numbers[j] < numbers[index_smallest]:
                index_smallest = j
        numbers[i], numbers[index_smallest] = numbers[index_smallest], numbers[i]


def lesson_16_6():
    """16.6  SELECTION SORT

    THE IDEA
      Divide the list into a SORTED part (left) and an UNSORTED part (right).
      At first the sorted part is empty. Repeatedly SELECT the smallest value
      in the unsorted part and swap it into the first unsorted position. Each
      pass makes the sorted part one element longer.

    ANALOGY
      Lining students up by height: find the shortest student and send them
      to the front; find the shortest of those remaining and send them next;
      and so on. Every choice is final.

    THE METHOD (book Figure 16.6.1)
      for i in range(len(numbers) - 1):        i = first unsorted position
          index_smallest = i
          for j in range(i + 1, len(numbers)): scan the rest of the unsorted part
              if numbers[j] < numbers[index_smallest]:
                  index_smallest = j           remember WHERE the smallest is
          swap numbers[i] and numbers[index_smallest]   once per pass, after the scan

    WORKED EXAMPLE - trace it by hand before running the code
      [29, 10, 14, 37, 13]
        i=0: smallest of [29, 10, 14, 37, 13] is 10, swap 29 and 10
             -> [10] | [29, 14, 37, 13]
        i=1: smallest of [29, 14, 37, 13] is 13, swap 29 and 13
             -> [10, 13] | [14, 37, 29]
        i=2: smallest of [14, 37, 29] is 14, already in place
             -> [10, 13, 14] | [37, 29]
        i=3: smallest of [37, 29] is 29, swap 37 and 29
             -> [10, 13, 14, 29] | [37]
      One element is left, and it must be the largest: done after N - 1 passes.

    WHY IT IS CORRECT
      After pass i, positions 0..i hold the i + 1 smallest values, in order.
      Each value placed was the smallest of everything remaining, so no later
      value can belong before it: elements left of the bar are FINAL.

    COST
      Comparisons: the inner loop runs (N-1) + (N-2) + ... + 1 = N(N - 1)/2
      times for EVERY input, even an already sorted one (Example 3):
          N = 5 -> 10      N = 10 -> 45      N = 1,000 -> 499,500
      So the best, average, and worst cases are all O(N^2).
      Swaps: exactly N - 1 in the book's code (an element already in place is
      swapped with itself). Few swaps help when moving data is expensive.
      Memory: O(1) extra - it sorts in place.
      Stable? No. A long-distance swap can carry a value past an equal value
      (Example 5).

    WHEN TO USE IT
      * Small lists, or when the simplest possible code matters most.
      * When moving elements is costly but comparing them is cheap: it makes
        at most N - 1 swaps.
    WHEN TO AVOID IT
      * Large lists.
      * Nearly sorted data: selection sort cannot take advantage of existing
        order (insertion sort can, 16.7).

    COMMON MISTAKES
      * Swapping INSIDE the inner loop. The swap belongs after the scan, once
        per pass. Swapping during the scan moves values that index_smallest
        still points to, which can produce a wrong result.
      * Starting the inner loop at 0 instead of i + 1. The scan then includes
        the sorted part, finds values that were already placed, and swaps them
        back out of position (Example 6).

    """
    heading("16.6  SELECTION SORT")

    example("Example 1: [29, 10, 14, 37, 13] (trace it by hand first)")
    numbers = [29, 10, 14, 37, 13]
    comparisons = selection_sort(numbers, show=True)
    print("Sorted:", numbers, "|", comparisons, "comparisons = 5 x 4 / 2")
    print("  For N=5, the scans do 4 + 3 + 2 + 1 = 10 comparisons.")
    print("  For N items: (N-1) + ... + 1 = N(N-1)/2 -> O(N^2).")
    print("  The swaps add O(N) work, so total work is still O(N^2).")

    example("Example 2: the book's program (Figure 16.6.1)")
    numbers = [10, 2, 78, 4, 45, 32, 7, 11]
    print("UNSORTED:", numbers)
    selection_sort(numbers)
    print("SORTED:  ", numbers)

    example("Example 3: the number of comparisons ignores the input's order")
    inputs = [("already sorted", [1, 2, 3, 4, 5, 6, 7, 8]),
              ("reversed", [8, 7, 6, 5, 4, 3, 2, 1]),
              ("mixed", [5, 1, 8, 3, 7, 2, 6, 4])]
    for label, values in inputs:
        print(f"  {label:<15} {values}: {selection_sort(values)} comparisons")
    for n in [10, 20, 40]:
        print(f"  N={n}: {selection_sort(list(range(n)))} comparisons = N(N - 1)/2")

    example("Example 4: real world - 100 m race results -> podium")
    times = [12.41, 11.87, 12.05, 11.62, 12.90, 11.95]
    runners = ["Ana", "Ben", "Cai", "Dee", "Eli", "Fay"]
    selection_sort_pairs(times, runners)
    print("Gold:", runners[0], times[0], "| Silver:", runners[1], times[1],
          "| Bronze:", runners[2], times[2])

    example("Example 5: selection sort is NOT stable")
    times = [12.0, 11.5, 12.0, 11.0]
    runners = ["Ana", "Ben", "Cai", "Dee"]
    print("before:", list(zip(runners, times)))
    selection_sort_pairs(times, runners)
    print("after: ", list(zip(runners, times)))
    print("Ana and Cai tied at 12.0, and Ana came first. Pass i=0 swapped Ana")
    print("with Dee, carrying Ana past Cai: the tied runners changed order.")

    example("Example 6: a common mistake - the inner loop starts at 0")
    numbers = [29, 10, 14, 37, 13]
    selection_sort_buggy(numbers)
    print("Result:", numbers, "<- not sorted")

    example("Check your answers to book activity 16.6.2")
    selection_sort([9, 8, 7, 6, 5], show=True)
    print()
    selection_sort([5, 9, 8, 7, 6], show=True)


# =============================================================================
# 16.7  INSERTION SORT
# =============================================================================
def insertion_sort(numbers, show=False):            # O(1) call setup; Figure 16.7.1
    """Sort numbers in place, smallest first. Return the comparison count.

    With show=False, pass i moves the value at most i places. In reverse order
    the moves total 1 + ... + (N-1) = N(N-1)/2, so worst-case time is O(N^2).
    show=True adds trace formatting and printing, O(N^2) overall.
    """
    comparisons = 0                 # O(1) setup
    for i in range(1, len(numbers)):  # O(1) per pass; N-1 passes -> O(N)
        j = i                        # O(1) assignment per pass
        steps = []                   # O(1) to start; trace-only
        # Insert numbers[i] into sorted part, stopping once it is in position
        while j > 0 and numbers[j] < numbers[j - 1]:  # O(1) test; at most i true passes
            comparisons += 1        # O(1) per comparison
            if show:                # O(1) check per move
                steps.append(f"{numbers[j]} < {numbers[j - 1]} swap")  # O(1) amortized
            # Swap numbers[j] and numbers[j - 1]
            temp = numbers[j]       # 3 swap assignments: O(1) per move
            numbers[j] = numbers[j - 1]  # O(1) assignment
            numbers[j - 1] = temp   # O(1) assignment
            j = j - 1              # O(1); move one position left
        if j > 0:                   # O(1) test after each pass
            comparisons += 1        # O(1); at most one final comparison per pass
            if show:                # O(1) check
                steps.append(f"{numbers[j]} < {numbers[j - 1]}? no, stop")  # O(1) amortized
        elif show:                   # O(1) check when value reaches the front
            steps.append("reached the front")  # O(1)
        if show:                    # O(1) check per pass
            print(f"  i={i}: insert {numbers[j]}: {', '.join(steps)}")  # O(i) format/output
            print(f"       -> {divided(numbers, i + 1)}")  # O(N) slice/format/output
    # Worst case: 1 + 2 + ... + (N-1) = N(N-1)/2 = O(N^2).
    # Best case: one comparison per pass, N-1 = O(N).
    return comparisons              # O(1)


def insertion_sort_buggy(numbers):
    """A COMMON MISTAKE, kept on purpose: the line j = j - 1 is missing."""
    for i in range(1, len(numbers)):
        j = i
        while j > 0 and numbers[j] < numbers[j - 1]:
            numbers[j], numbers[j - 1] = numbers[j - 1], numbers[j]
            # BUG: j = j - 1 is missing, so the value moves at most one place


def count_inversions(values):
    """Count the pairs that are out of order: i < j but values[i] > values[j]."""
    count = 0
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            if values[i] > values[j]:
                count += 1
    return count


def lesson_16_7():
    """16.7  INSERTION SORT

    THE IDEA
      Divide the list into a SORTED part (left) and an UNSORTED part (right).
      The sorted part starts as just the first element (one element is always
      sorted). Take the next unsorted value and INSERT it into its correct
      place in the sorted part, by swapping it to the left while it is smaller
      than its left neighbour.

    ANALOGY
      Sorting playing cards in your hand: pick up the next card and slide it
      left until the card before it is not larger.

    THE METHOD (book Figure 16.7.1)
      for i in range(1, len(numbers)):      numbers[i] is the value to insert
          j = i
          while j > 0 and numbers[j] < numbers[j - 1]:
              swap numbers[j] and numbers[j - 1]     move it one place left
              j = j - 1
      The while loop stops when the value reaches the front (j == 0) or when
      its left neighbour is not larger.

    WORKED EXAMPLE - trace it by hand before running the code
      [29, 10, 14, 37, 13]
        i=1 insert 10: 10 < 29 swap; reached the front
            -> [10, 29] | [14, 37, 13]
        i=2 insert 14: 14 < 29 swap; 14 < 10? no, stop
            -> [10, 14, 29] | [37, 13]
        i=3 insert 37: 37 < 29? no, stop (37 stays where it is)
            -> [10, 14, 29, 37] | [13]
        i=4 insert 13: 13 < 37 swap; 13 < 29 swap; 13 < 14 swap;
                       13 < 10? no, stop
            -> [10, 13, 14, 29, 37] | []
      In total: 8 comparisons and 5 swaps.

    WHY IT IS CORRECT
      Before pass i, positions 0..i-1 are sorted. The new value moves left
      past exactly the values that are larger than it, and stops behind the
      first value that is not larger. So after pass i, positions 0..i are
      sorted. Compare with selection sort: here the left part is sorted SO
      FAR, but it is not final - a later, smaller value can still be inserted
      in front of it (13 above).

    COST
      Best case, an already sorted list: each pass makes 1 comparison and no
      swaps, so N - 1 comparisons in total -> O(N).
      Worst case, a reversed list: every value travels to the front, so
      1 + 2 + ... + (N - 1) = N(N - 1)/2 comparisons -> O(N^2).
      Average case, random order: about N^2/4 swaps -> O(N^2).
      NEARLY SORTED lists are fast. A pair of values in the wrong order is
      called an INVERSION. Each swap fixes exactly one inversion, so
          swaps       = the number of inversions
          comparisons = swaps + the number of passes that end with a "no"
      When only a few values are out of place there are few inversions, and
      the cost is close to O(N) (Example 3).
      Memory: O(1) extra - it sorts in place.
      Stable? Yes. It swaps only when numbers[j] < numbers[j - 1] (strictly
      less), so a value never moves past an equal value.

    WHEN TO USE IT
      * Small lists, and lists that are sorted or nearly sorted.
      * Values that arrive one at a time and must stay in order (Example 4).
    WHEN TO AVOID IT
      * Large lists in random order.
    USED IN
      Python's built-in sort (Timsort) sorts short pieces of a list with
      binary insertion sort, a variant of insertion sort, before merging them.

    COMMON MISTAKES
      * Forgetting j = j - 1. Each value then moves at most one place, and the
        list usually ends up unsorted (Example 5).
      * Writing the condition the other way round:
            while numbers[j] < numbers[j - 1] and j > 0:
        In Python this happens not to crash: when j is 0, numbers[j - 1] is
        numbers[-1], the LAST element, and the j > 0 test still stops the
        loop. In many other languages it reads outside the list. Put j > 0
        first, so numbers[j - 1] is used only when j - 1 is a valid index.
      * Using <= instead of <. The list is still sorted, but equal values are
        swapped past each other, so the sort is no longer stable.

    """
    heading("16.7  INSERTION SORT")

    example("Example 1: [29, 10, 14, 37, 13] (trace it by hand first)")
    numbers = [29, 10, 14, 37, 13]
    comparisons = insertion_sort(numbers, show=True)
    print("Sorted:", numbers, "|", comparisons, "comparisons")
    print("  Worst case: pass i moves up to i places.")
    print("  For N items: 1 + 2 + ... + (N-1) = N(N-1)/2 -> O(N^2).")
    print("  Already sorted: 1 comparison per pass, N-1 total -> O(N).")

    example("Example 2: the book's program (Figure 16.7.1)")
    numbers = [10, 2, 78, 4, 45, 32, 7, 11]
    insertion_sort(numbers)
    print("SORTED:", numbers)

    example("Example 3: the order of the input matters (N = 1,000)")
    nearly = list(range(1000))
    nearly[500], nearly[700] = nearly[700], nearly[500]  # two values out of place
    inputs = [("sorted", list(range(1000))), ("nearly sorted", nearly),
              ("reversed", list(range(1000, 0, -1)))]
    for label, values in inputs:
        inversions = count_inversions(values)
        comparisons = insertion_sort(values)
        print(f"  {label:<14} {inversions:>7,} inversions -> {comparisons:>7,} comparisons")
    print("  Each swap fixes exactly one inversion, so swaps = inversions.")

    example("Example 4: real world - a live leaderboard, highest score first")
    leaderboard = []
    for new_score in [420, 380, 510, 395, 600, 450]:
        leaderboard.append(new_score)
        j = len(leaderboard) - 1
        while j > 0 and leaderboard[j] > leaderboard[j - 1]:
            leaderboard[j], leaderboard[j - 1] = leaderboard[j - 1], leaderboard[j]
            j -= 1
        print(f"  new score {new_score}: {leaderboard}")
    print("  Each new score costs one insertion pass, O(N), not a full re-sort.")

    example("Example 5: a common mistake - forgetting j = j - 1")
    numbers = [29, 10, 14, 37, 13]
    insertion_sort_buggy(numbers)
    print("Result:", numbers, "<- not sorted: each value moved at most one place")

    example("Check your answers to book activities 16.7.2 and 16.7.6")
    for values in ([20, 14, 85, 3, 9], [10, 20, 6, 14, 7], [1, 9, 17, 18, 2],
                   [10, 11, 12, 13, 14, 15], [10, 11, 12, 13, 14, 7]):
        print(f"{values}:")
        insertion_sort(values, show=True)


# =============================================================================
# 16.8  QUICKSORT
# =============================================================================
def partition(numbers, i, k, show=False):          # Figure 16.8.1
    """Partition numbers[i..k] around the value in the middle position.

    Afterwards numbers[i..h] holds values <= pivot and numbers[h+1..k] holds
    values >= pivot. Returns h, the last index of the low part.
    show=True prints where l and h stop, and every swap.
    """
    # Pick middle element as pivot
    midpoint = i + (k - i) // 2
    pivot = numbers[midpoint]
    if show:
        print(f"  partition {numbers[i:k + 1]}: midpoint {midpoint}, pivot {pivot}")
    done = False
    l = i
    h = k
    while not done:
        # Increment l while numbers[l] < pivot
        while numbers[l] < pivot:
            l = l + 1
        # Decrement h while pivot < numbers[h]
        while pivot < numbers[h]:
            h = h - 1
        # Zero or one items remaining: all numbers are partitioned. Return h
        if l >= h:
            done = True
            if show:
                print(f"    l stops at {l}, h stops at {h}: l >= h, so return h = {h}")
        else:
            if show:
                print(f"    l stops at {l} (value {numbers[l]}), "
                      f"h stops at {h} (value {numbers[h]}): swap them")
            # Swap numbers[l] and numbers[h], update l and h
            temp = numbers[l]
            numbers[l] = numbers[h]
            numbers[h] = temp
            l = l + 1
            h = h - 1
            if show:
                print(f"      -> {numbers[i:k + 1]}")
    return h


def quicksort(numbers, i, k, show=False, level=0):  # Figure 16.8.1
    """Sort numbers[i..k] in place, smallest first.

    show=True prints each partition. level is used only by the printout: each
    recursive call is indented one step further than the call that made it.
    """
    # Base case: one or zero entries, partition is already sorted
    if i >= k:
        return
    if show:
        before = numbers[i:k + 1]
        pivot = numbers[i + (k - i) // 2]
    # j = location of the last item in the low partition
    j = partition(numbers, i, k)
    if show:
        print(f"  {'  ' * level}{before} pivot {pivot} -> "
              f"low {numbers[i:j + 1]} | high {numbers[j + 1:k + 1]}")
    # Recursively sort low partition (i to j) and high partition (j + 1 to k)
    quicksort(numbers, i, j, show, level + 1)
    quicksort(numbers, j + 1, k, show, level + 1)


def quicksort_levels(numbers, i, k):
    """Sort numbers[i..k] exactly like quicksort() and return the number of
    levels of partitioning (the depth of the recursion)."""
    if i >= k:
        return 0
    j = partition(numbers, i, k)
    return 1 + max(quicksort_levels(numbers, i, j),
                   quicksort_levels(numbers, j + 1, k))


def quicksort_skips_j(numbers, i, k):
    """A COMMON MISTAKE, kept on purpose: recursing on (i, j - 1)."""
    if i >= k:
        return
    j = partition(numbers, i, k)
    quicksort_skips_j(numbers, i, j - 1)    # BUG: index j is never sorted
    quicksort_skips_j(numbers, j + 1, k)


def lesson_16_8():
    """16.8  QUICKSORT

    THE IDEA (divide and conquer)
      1. Choose a PIVOT value. The book uses the value in the middle position.
      2. PARTITION the range: rearrange it so that a LOW part holds values
         <= pivot and a HIGH part holds values >= pivot.
      3. Quicksort the low part and the high part in the same way. This is
         RECURSION: the function calls itself on smaller parts.
      A part with 0 or 1 element is already sorted. This BASE CASE stops the
      recursion. No combining step is needed at the end: every low value
      already belongs before every high value.

    ANALOGY
      A teacher sorting a class by height: "shorter than Sam to the left,
      taller to the right." The same instruction is then repeated inside each
      group, until every group has at most one student.

    HOW PARTITION WORKS (book Figure 16.8.1): two markers move toward each other
      pivot = numbers[midpoint], where midpoint = i + (k - i) // 2
      l starts at the left end (i); h starts at the right end (k). Repeat:
          move l right while numbers[l] < pivot    l stops at a value >= pivot
          move h left while pivot < numbers[h]     h stops at a value <= pivot
          if l >= h: stop and return h              the markers met or crossed
          else: swap numbers[l] and numbers[h], then l += 1 and h -= 1
      Each swap sends a value that is too large to the right and a value that
      is too small to the left. Afterwards numbers[i..h] is the low part and
      numbers[h+1..k] is the high part.

    WORKED EXAMPLE 1 - one partition of [4, 34, 10, 25, 1] (i = 0, k = 4)
      midpoint = 0 + 4 // 2 = 2, so the pivot is 10
      l stops at index 1 (34), h stops at index 4 (1): swap -> [4, 1, 10, 25, 34]
      l stops at index 2 (10), h stops at index 2 (10): l >= h, return h = 2
      low [4, 1, 10] (all <= 10) | high [25, 34] (all >= 10)
      The low part is not sorted yet; the recursive calls finish the job.

    WORKED EXAMPLE 2 - the whole sort of [6, 9, 4, 1, 8]
      Each indented line is a recursive call on a smaller part:
        [6, 9, 4, 1, 8] pivot 4 -> low [1, 4] | high [9, 6, 8]
          [1, 4] pivot 1 -> low [1] | high [4]
          [9, 6, 8] pivot 6 -> low [6] | high [9, 8]
            [9, 8] pivot 9 -> low [8] | high [9]
      Parts of size 1 are base cases and print nothing. Result [1, 4, 6, 8, 9].

    WHY IT IS CORRECT
      After a partition, every low value is <= the pivot <= every high value.
      So once both parts are sorted, the whole range is sorted. Each part is
      smaller than the range (the book's partition returns an h with
      i <= h < k), so the recursion always reaches the base case.

    COST
      Partitioning a range of n elements takes O(n) steps: the two markers
      together cross the range about once. On each LEVEL of the recursion,
      the parts being partitioned add up to at most N elements.
      * Typical case: the pivot splits each part roughly in half, giving
        about log2 N levels of O(N) work -> O(N log N). With the book's middle
        pivot, an already sorted list splits exactly in half (Example 4).
      * Worst case: every partition splits off just one element. That gives
        N - 1 levels, on parts of size N, N - 1, ..., 2: about N^2/2 steps
        -> O(N^2). With the middle pivot this needs an unusual ordering
        (Example 5 shows one), but it can happen. Libraries lower the risk by
        choosing the pivot at random, or as the median of three values.
      Memory: no second list is needed (in place), but every unfinished
      recursive call uses a little memory: about log2 N levels typically, up
      to N - 1 levels in the worst case.
      Stable? No. Long-distance swaps can change the order of equal values.

    WHEN TO USE IT
      * General-purpose sorting of data in memory; it is usually very fast in
        practice.
      * When memory is tight: it needs no temporary list.
    WHEN TO AVOID IT
      * When a guaranteed O(N log N) worst case is required (use merge sort).
      * When the sort must be stable.

    COMMON MISTAKES
      * midpoint = (k - i) // 2 forgets "+ i", so it computes the wrong
        position whenever the range does not start at index 0. The pivot can
        then come from OUTSIDE the range, and the partition may fail to make
        the parts smaller: the recursion never stops and Python raises
        RecursionError. A small test can still pass by luck, so test the
        function on several different lists.
      * Recursing on (i, j - 1) and (j + 1, k). The book's partition does NOT
        put the pivot at index j, so skipping index j can leave a value in the
        wrong place (Example 6).
      * A missing or wrong base case: the recursion never stops, and Python
        raises RecursionError (by default after about 1,000 nested calls).

    CHECK YOURSELF
      Book activity 16.8.2 - give the midpoint and the pivot:
        a. [1, 2, 3, 4, 5], i = 0, k = 4
        b. [200, 11, 38, 9], i = 0, k = 3
        c. [55, 7, 81, 26, 0, 34, 68, 125], i = 3, k = 7
      Book activity 16.8.3 - is each partition correct?
        d. pivot 35: low [1, 4, 35] | high [62, 98]
        e. pivot 65: low [29, 17, 65] | high [39, 84]
      Book activities 16.8.6 and 16.8.7 - how many levels of partitioning?
        f. Every partition splits into equal halves: 8 elements? 1,024?
        g. The pivot is always the smallest value. In [7, 4, 2, 25, 19], what
           is the first low partition? How many levels for 5 elements? For
           1,024?
      New
        h. Partition [8, 3, 6, 1, 4] with i = 0, k = 4. What is the pivot,
           which h is returned, and what are the low and high parts? Where
           does the pivot end up?
        i. Why is no "merge" step needed after the two recursive calls?
    ANSWERS
        a. midpoint 2, pivot 3      b. midpoint 1, pivot 11
        c. midpoint 5, pivot 34
        d. True      e. False: 39 < 65 is in the high part
        f. 3 levels; 10 levels
        g. [2]; 4 levels; 1,023 levels, which means O(N^2) work
        h. Pivot 6 (index 2). Swap 8 and 4, then 6 and 1: [4, 3, 1, 6, 8], and
           h = 2. Low [4, 3, 1] | high [6, 8]. The pivot ends at index 3, NOT
           at the returned index 2.
        i. Every low value is <= every high value, so the sorted low part
           followed by the sorted high part is already in order.
    """
    heading("16.8  QUICKSORT")

    example("Example 1: one partition, step by step (from the book)")
    numbers = [4, 34, 10, 25, 1]
    h = partition(numbers, 0, 4, show=True)
    print("low", numbers[:h + 1], "| high", numbers[h + 1:],
          "<- the parts are not sorted yet")

    example("Example 2: the whole sort of [6, 9, 4, 1, 8] (indentation = recursion)")
    numbers = [6, 9, 4, 1, 8]
    quicksort(numbers, 0, len(numbers) - 1, show=True)
    print("Sorted:", numbers)

    example("Example 3: the book's program (Figure 16.8.1)")
    numbers = [10, 2, 78, 4, 45, 32, 7, 11]
    quicksort(numbers, 0, len(numbers) - 1)
    print("SORTED:", numbers)

    example("Example 4: how many levels for N = 1,024? (even halving: log2 N = 10)")
    rng = random.Random(16)              # fixed seed: the same list every run
    inputs = [("sorted", list(range(1024))),
              ("reversed", list(range(1024, 0, -1))),
              ("random order", rng.sample(range(100_000), 1024))]
    for label, values in inputs:
        print(f"  {label:<13} {quicksort_levels(values, 0, len(values) - 1):>3} levels")
    print("  The middle pivot splits sorted and reversed lists exactly in half.")

    example("Example 5: an unlucky input - every partition splits off one element")
    unlucky = [1, 4, 6, 8, 2, 5, 3, 7]
    quicksort(unlucky[:], 0, len(unlucky) - 1, show=True)   # sort a copy
    print("  levels:", quicksort_levels(unlucky[:], 0, len(unlucky) - 1),
          "(N - 1), instead of 3 for even halving")
    count = 0
    for order in permutations(range(1, 9)):
        if quicksort_levels(list(order), 0, 7) == 7:
            count += 1
    print(f"  Only {count} of the 40,320 orderings of 1..8 are this unlucky.")

    example("Example 6: a common mistake - recursing on (i, j - 1) and (j + 1, k)")
    numbers = [8, 3, 6, 1, 4]
    quicksort_skips_j(numbers, 0, 4)
    print("Result:", numbers, "<- not sorted")
    demo = [8, 3, 6, 1, 4]
    j = partition(demo, 0, 4)
    print(f"Why: partition gives {demo} and j = {j}. Index {j} holds {demo[j]},",
          "not the pivot 6,")
    print(f"so skipping index j left the {demo[j]} out of place.")

    example("Example 7: real world - the median home price")
    prices = [315_000, 289_900, 450_000, 199_500, 375_250,
              520_000, 260_000, 410_000, 335_000]
    quicksort(prices, 0, len(prices) - 1)
    print("sorted prices:", prices)
    print("median price: ", prices[len(prices) // 2])

    example("Check your answers to book activities 16.8.2 and 16.8.3")
    for values, i, k in [([1, 2, 3, 4, 5], 0, 4), ([200, 11, 38, 9], 0, 3),
                         ([55, 7, 81, 26, 0, 34, 68, 125], 3, 7)]:
        midpoint = i + (k - i) // 2
        print(f"  {values}, i={i}, k={k}: midpoint {midpoint}, pivot {values[midpoint]}")
    for low, pivot, high in [([1, 4, 35], 35, [62, 98]), ([29, 17, 65], 65, [39, 84])]:
        correct = all(v <= pivot for v in low) and all(v >= pivot for v in high)
        print(f"  pivot {pivot}: {low} | {high} correctly partitioned? {correct}")


# =============================================================================
# 16.9  MERGE SORT
# =============================================================================
def merge(numbers, i, j, k, show=False):            # Figure 16.9.1
    """Merge the sorted ranges numbers[i..j] and numbers[j+1..k].

    show=True prints every comparison and the merged list as it grows.
    """
    merged_size = k - i + 1                  # Size of merged partition
    merged_numbers = [0] * merged_size       # Temporary list for merged numbers
    merge_pos = 0                            # Position to insert merged number
    left_pos = i                             # Initialize left partition position
    right_pos = j + 1                        # Initialize right partition position
    if show:
        print(f"  merge left {numbers[i:j + 1]} and right {numbers[j + 1:k + 1]}")
    # Add smallest element from left or right partition to merged numbers
    while left_pos <= j and right_pos <= k:
        if numbers[left_pos] <= numbers[right_pos]:
            if show:
                a, b = numbers[left_pos], numbers[right_pos]
                step = f"{a} <= {b}: take {a} (left)"
            merged_numbers[merge_pos] = numbers[left_pos]
            left_pos = left_pos + 1
        else:
            if show:
                a, b = numbers[left_pos], numbers[right_pos]
                step = f"{a} > {b}: take {b} (right)"
            merged_numbers[merge_pos] = numbers[right_pos]
            right_pos = right_pos + 1
        merge_pos = merge_pos + 1
        if show:
            print(f"    {step:<28} merged so far {merged_numbers[:merge_pos]}")
    if show:
        comparisons = merge_pos             # one comparison per value taken above
        empty_side = "left" if left_pos > j else "right"
        rest = numbers[left_pos:j + 1] + numbers[right_pos:k + 1]
        print(f"    the {empty_side} half is empty: copy {rest} without comparing")
    # If left partition is not empty, add remaining elements to merged numbers
    while left_pos <= j:
        merged_numbers[merge_pos] = numbers[left_pos]
        left_pos = left_pos + 1
        merge_pos = merge_pos + 1
    # If right partition is not empty, add remaining elements to merged numbers
    while right_pos <= k:
        merged_numbers[merge_pos] = numbers[right_pos]
        right_pos = right_pos + 1
        merge_pos = merge_pos + 1
    # Copy merged numbers back to numbers
    for merge_pos in range(merged_size):
        numbers[i + merge_pos] = merged_numbers[merge_pos]
    if show:
        print(f"    result {numbers[i:k + 1]} ({comparisons} comparisons)")


def merge_sort(numbers, i, k, show=False, level=0):  # Figure 16.9.1
    """Sort numbers[i..k], smallest first. The result is written back into
    numbers, but every merge uses a temporary list: merge sort is not in place.

    show=True prints every split and every merge. level is used only by the
    printout: each recursive call is indented one step further.
    """
    if i < k:
        j = (i + k) // 2                     # Find the midpoint in the partition
        indent = "  " * level
        if show:
            print(f"  {indent}split {numbers[i:k + 1]} -> "
                  f"{numbers[i:j + 1]} | {numbers[j + 1:k + 1]}")
        # Recursively sort left and right partitions
        merge_sort(numbers, i, j, show, level + 1)
        merge_sort(numbers, j + 1, k, show, level + 1)
        if show:
            halves = f"{numbers[i:j + 1]} + {numbers[j + 1:k + 1]}"
        # Merge left and right partition in sorted order
        merge(numbers, i, j, k)
        if show:
            print(f"  {indent}merge {halves} -> {numbers[i:k + 1]}")


def merge_sort_levels(size):
    """How many levels of splitting merge_sort uses for a list of this size."""
    if size <= 1:
        return 0
    left_size = (size + 1) // 2     # j = (i + k) // 2 gives the left half the extra one
    return 1 + max(merge_sort_levels(left_size), merge_sort_levels(size - left_size))


def lesson_16_9():
    """16.9  MERGE SORT

    THE IDEA (divide and conquer)
      1. SPLIT the list into two halves by position (no comparisons needed).
      2. Merge sort each half (recursion). A part with 1 element is already
         sorted: this is the BASE CASE.
      3. MERGE the two sorted halves into one sorted list.
      Quicksort does its main work BEFORE its recursive calls (partitioning
      by value). Merge sort does its main work AFTER them (merging).

    ANALOGY
      Two piles of exams, each already in alphabetical order. To combine
      them, compare the TOP exam of each pile and take the one that comes
      first. Repeat until one pile is empty, then add the rest of the other.

    THE METHOD (book Figure 16.9.1)
      merge_sort(numbers, i, k):
          if i < k:                           at least 2 elements
              j = (i + k) // 2                left half i..j, right half j+1..k
              merge_sort(numbers, i, j)
              merge_sort(numbers, j + 1, k)
              merge(numbers, i, j, k)
      When a part has an odd number of elements, the LEFT half gets the extra
      one: [50, 20, 40, 10, 30] splits into [50, 20, 40] | [10, 30].

    HOW MERGE WORKS
      left_pos marks the front of the left half; right_pos marks the front
      of the right half. While both halves still have elements:
          if numbers[left_pos] <= numbers[right_pos]: take the left one
          else:                                       take the right one
      Then copy whatever remains of the other half, and finally copy the
      temporary list back into numbers[i..k].
      Why comparing only the two FRONT elements is enough: each half is
      sorted, so its front is its smallest remaining value. The smaller of
      the two fronts is therefore the smallest value left in either half.

    WORKED EXAMPLE 1 - the whole sort of [38, 27, 43, 3]
        split [38, 27, 43, 3] -> [38, 27] | [43, 3]
          split [38, 27] -> [38] | [27]
          merge [38] + [27] -> [27, 38]
          split [43, 3] -> [43] | [3]
          merge [43] + [3] -> [3, 43]
        merge [27, 38] + [3, 43] -> [3, 27, 38, 43]

    WORKED EXAMPLE 2 - one merge: left [3, 8, 11], right [4, 18, 25]
        3 <= 4: take 3      8 > 4: take 4       8 <= 18: take 8
        11 <= 18: take 11   the left half is empty: copy [18, 25]
        result [3, 4, 8, 11, 18, 25], using 4 comparisons for 6 elements

    WHY IT IS CORRECT
      A 1-element list is sorted. If both halves are sorted, merge produces a
      sorted list that contains every element of both halves. Applying this at
      every level, from single elements upward, sorts the whole list.

    COST
      Levels: halving until the parts have 1 element takes log2 N levels,
      rounded up: 8 -> 3, 1,000 -> 10, 2,048 -> 11.
      Work per level: the merges on one level handle each element once, so
      O(N) per level. (Merging halves of sizes a and b takes at most
      a + b - 1 comparisons.)
      Total: O(N log N) in the best, average, AND worst case. The split
      depends only on N, never on the values - a guarantee quicksort lacks.
      Memory: O(N) extra for the temporary list; merge sort is NOT in place.
      Stable? Yes, because merge uses <=: on a tie it takes the LEFT element,
      which came first in the original list.

    WHEN TO USE IT
      * When you need a GUARANTEED O(N log N) time, or a STABLE sort.
      * Data too large for memory: sort chunks that fit, save each sorted
        chunk, then merge the chunks (this is called external sorting).
      * Combining lists that are already sorted: one merge is O(N) (Example 6).
    WHEN TO AVOID IT
      * When memory is tight: it needs a temporary list as large as the part
        being merged.
    USED IN
      Python's sort() and sorted() use Timsort, a hybrid of merge sort and
      insertion sort.

    COMMON MISTAKES
      * j = (i + k) / 2 makes a float, and a list index cannot be a float:
        use //.
      * Forgetting to copy merged_numbers back into numbers: the merged result
        is lost.
      * Using < instead of <= in merge: the list is still sorted, but on a tie
        the RIGHT element is taken first, so the sort is no longer stable.

    CHECK YOURSELF
      Book activity 16.9.2 - give j and the two halves:
        a. [1, 2, 3, 4, 5], i = 0, k = 4
        b. [34, 78, 14, 23, 8, 35], i = 3, k = 5
      Book activity 16.9.4
        c. Merge [14, 18, 35] and [17, 38, 49]: in what order are the values
           added to the temporary list?
      Book activity 16.9.5
        d. How many levels of splitting for 8 elements? For 2,048?
        e. Merging two partitions of 250 elements needs a temporary list of
           what size?
      New
        f. Merge [2, 6, 7] with [1, 4]. List every comparison. Which values
           are copied without a comparison?
        g. Why does merge sort take O(N log N) time even on a sorted list?
        h. At most how many comparisons does merging two halves of 4 elements
           each take?
    ANSWERS
        a. j = 2, left [1, 2, 3], right [4, 5]
        b. j = 4, left [23, 8], right [35]
        c. 14, 17, 18, 35, 38, 49
        d. 3; 11       e. 500
        f. 2 > 1 take 1; 2 <= 4 take 2; 6 > 4 take 4. Then 6 and 7 are copied
           without comparing (3 comparisons in total).
        g. It always splits by position and merges every element on every
           level; it never checks whether the list is already in order.
        h. 7 = 4 + 4 - 1
    """
    heading("16.9  MERGE SORT")

    example("Example 1: the whole sort of [38, 27, 43, 3] (indentation = recursion)")
    numbers = [38, 27, 43, 3]
    merge_sort(numbers, 0, len(numbers) - 1, show=True)
    print("Sorted:", numbers)

    example("Example 2: one merge, step by step (book Animation 16.9.3)")
    numbers = [3, 8, 11, 4, 18, 25]
    merge(numbers, 0, 2, 5, show=True)

    example("Example 3: the book's program (Figure 16.9.1)")
    numbers = [10, 2, 78, 4, 45, 32, 7, 11]
    merge_sort(numbers, 0, len(numbers) - 1)
    print("SORTED:", numbers)

    example("Example 4: an odd number of elements - the left half gets the extra one")
    numbers = [50, 20, 40, 10, 30]
    merge_sort(numbers, 0, len(numbers) - 1, show=True)

    example("Example 5: the number of levels depends only on N")
    for n in [8, 1000, 2048]:
        print(f"  N={n}: {merge_sort_levels(n)} levels (log2 N = {log2(n):.2f})")
    print("  Sorted, reversed, and random lists of the same size split the same")
    print("  way, so merge sort is O(N log N) for every input.")

    example("Example 6: real world - combine two sorted class rosters")
    roster = ["Ava", "Diego", "Maya", "Sam"] + ["Ben", "Chloe", "Noor", "Zoe"]
    merge(roster, 0, 3, 7)
    print("combined roster:", roster)
    print("Both halves were already sorted, so one O(N) merge was enough.")

    example("Check your answers to book activities 16.9.2 and 16.9.4")
    for values, i, k in [([1, 2, 3, 4, 5], 0, 4), ([34, 78, 14, 23, 8, 35], 3, 5)]:
        j = (i + k) // 2
        print(f"  {values}, i={i}, k={k}: j={j}, "
              f"left {values[i:j + 1]}, right {values[j + 1:k + 1]}")
    merge([14, 18, 35, 17, 38, 49], 0, 2, 5, show=True)


# =============================================================================
# WHICH ALGORITHM WHEN?  (and a race)
# =============================================================================
def run_sort(name, numbers):
    """Sort numbers in place with the named algorithm from this chapter."""
    if name == "selection sort":
        selection_sort(numbers)
    elif name == "insertion sort":
        insertion_sort(numbers)
    elif name == "quicksort":
        quicksort(numbers, 0, len(numbers) - 1)
    elif name == "merge sort":
        merge_sort(numbers, 0, len(numbers) - 1)
    else:
        numbers.sort()                  # Python's built-in sort (Timsort)


def lesson_guide():
    """WHICH ALGORITHM WHEN?  (and a race)

    SEARCHING
      Unsorted list, searched once or a few times ....... linear search  O(N)
      Sorted list (even for a single search) ............ binary search  O(log N)
      Unsorted list that will be searched many times .... sort it once, then
                                                          use binary search

    SORTING
      A tiny list; the simplest code ................... insertion or selection
      Nearly sorted, or values arriving one at a time .. insertion sort (near O(N))
      Moving elements is expensive ..................... selection sort (<= N-1 swaps)
      General purpose, little spare memory ............. quicksort      (typically O(N log N))
      Guaranteed time, stable order, or huge data ...... merge sort     (always O(N log N))
      Everyday Python code ............................. sorted() or list.sort()

    SUMMARY
      Algorithm        Best         Average      Worst        Extra memory  Stable?
      Linear search    O(1)         O(N)         O(N)         O(1)          -
      Binary search    O(1)         O(log N)     O(log N)     O(1)          -
      Selection sort   O(N^2)       O(N^2)       O(N^2)       O(1)          no
      Insertion sort   O(N)         O(N^2)       O(N^2)       O(1)          yes
      Quicksort        O(N log N)   O(N log N)   O(N^2)       recursion*    no
      Merge sort       O(N log N)   O(N log N)   O(N log N)   O(N)          yes
      * Quicksort needs no second list, but its unfinished recursive calls use
        memory: about log2 N levels typically, up to N - 1 in the worst case.

    READING THE RACE BELOW
      Every algorithm sorts the same random numbers at N = 2,000 and at
      N = 4,000, and every result is checked against Python's sorted().
      * Times depend on the computer, so compare the RATIOS, not the seconds.
        On random data, selection and insertion sort do work that grows like
        N^2, so doubling N should multiply their time by about 4. Quicksort
        and merge sort do work that grows like N log N, so their time should
        grow by a little more than 2 (about 2.2 from 2,000 to 4,000).
      * Selection and insertion sort have the same Big O but different
        constants, so their times differ. Big O describes how time GROWS, not
        the exact time.
      * list.sort() (Timsort) is implemented in C in standard Python, so it is
        far faster than any sort written in Python - but its time also grows
        like N log N.
    """
    title, body = getdoc(lesson_guide).split("\n", 1)
    heading(title)
    print(body.strip("\n"))

    example("The race: the same random numbers for every algorithm")
    rng = random.Random(16)              # fixed seed: the same numbers every run
    small = [rng.randint(0, 99_999) for _ in range(2000)]
    large = [rng.randint(0, 99_999) for _ in range(4000)]
    print(f"  {'algorithm':<15} {'N = 2,000':>11} {'N = 4,000':>11} {'ratio':>7}  correct?")
    for name in ["selection sort", "insertion sort", "quicksort", "merge sort",
                 "list.sort()"]:
        seconds = []
        correct = True
        for data in (small, large):
            numbers = data[:]            # every algorithm gets its own copy
            start = time.perf_counter()
            run_sort(name, numbers)
            seconds.append(time.perf_counter() - start)
            correct = correct and numbers == sorted(data)
        print(f"  {name:<15} {seconds[0] * 1000:8.1f} ms {seconds[1] * 1000:8.1f} ms"
              f" {seconds[1] / seconds[0]:6.1f}x  {correct}")
    print("  Your times will differ. Compare the ratios with 4 (work that grows")
    print("  like N^2) and about 2.2 (work that grows like N log N).")


# =============================================================================
# PRACTICE PROBLEMS
# =============================================================================
def lesson_practice():
    """PRACTICE PROBLEMS

    Solve each problem on paper first. Then run this lesson: it prints the
    answer, or a step-by-step trace, for every problem.

    P1  Guess my number (1-100). The computer guesses with binary search and
        is told "higher" or "lower". What is the largest number of guesses it
        can ever need? Trace its guesses when the secret number is 73.
    P2  Finish Exercise 3 of 16.2: find the FIRST 3 in [1, 3, 3, 3, 3, 5, 8].
        When a match is found, how do you keep searching to the left?
    P3  Sort these (name, score) records from highest to lowest score with
        insertion sort, comparing scores only:
            [("Ana", 88), ("Ben", 95), ("Cai", 72), ("Dee", 95), ("Eli", 88)]
        Ben and Dee tie at 95. Who comes first, and why?
    P4  Name the Big O of each code shape:
            a. for x in a: ...        and after it        for y in a: ...
            b. for x in a:
                   for y in a: ...
            c. for x in a:
                   for y in range(10): ...
            d. while n > 1:
                   n = n // 2
    P5  The numbers 0 to 999 are in order, except that the values at indices
        500 and 501 have been swapped. How many comparisons do insertion sort
        and selection sort make?
    P6  Binary search in [4, 9, 15, 23, 31, 42, 56, 68, 77]. List the mid
        indices when searching for 23, and when searching for 60.
    P7  Partition [8, 3, 6, 1, 4] with the book's partition (i = 0, k = 4).
        Give every swap, the returned index, and the low and high parts.
    P8  Merge sort [7, 2, 6, 1, 4]. Write every split and every merge.
    P9  Which algorithm would you choose, and why?
            a. Find the first transaction over $500 in an unsorted list.
            b. Look up student IDs in a sorted roster of 30,000 IDs, thousands
               of times a day.
            c. Add one new name to an alphabetical list of 50 contacts.
            d. Sort 10 million log records. The running time must be
               guaranteed, and records with equal timestamps must keep their
               original order.
            e. Arrange 20 heavy boxes by weight. Weighing a box is quick;
               moving a box is hard work.
    P10 For N = 1,000, give (a) selection sort's comparisons, (b) insertion
        sort's comparisons on an already sorted list, (c) binary search's
        worst-case steps, and (d) merge sort's levels of splitting.
    """
    heading("PRACTICE PROBLEMS - answers and traces")

    example("P1: guess my number (1-100) with binary search")
    print("Most guesses ever needed: floor(log2 100) + 1 =", (100).bit_length())
    worst = max(binary_search_steps(list(range(1, 101)), s) for s in range(1, 101))
    print("Checked by trying every secret number from 1 to 100:", worst)
    secret, low, high, guesses = 73, 1, 100, 0
    while True:
        guess = (low + high) // 2
        guesses += 1
        if guess < secret:
            print(f"  guess {guess}: higher")
            low = guess + 1
        elif guess > secret:
            print(f"  guess {guess}: lower")
            high = guess - 1
        else:
            print(f"  guess {guess}: correct after {guesses} guesses")
            break

    example("P2: the FIRST 3 in [1, 3, 3, 3, 3, 5, 8]")
    data = [1, 3, 3, 3, 3, 5, 8]
    low, high, found = 0, len(data) - 1, -1
    while high >= low:
        mid = (high + low) // 2
        if data[mid] < 3:
            low = mid + 1
        elif data[mid] > 3:
            high = mid - 1
        else:
            found = mid              # remember this match ...
            high = mid - 1           # ... and keep looking LEFT for an earlier one
        print(f"  checked index {mid} (value {data[mid]}); first 3 found so far: {found}")
    print("The first 3 is at index", found)

    example("P3: insertion sort of records, highest score first")
    records = [("Ana", 88), ("Ben", 95), ("Cai", 72), ("Dee", 95), ("Eli", 88)]
    for i in range(1, len(records)):
        j = i
        while j > 0 and records[j][1] > records[j - 1][1]:    # compare scores only
            records[j], records[j - 1] = records[j - 1], records[j]
            j -= 1
    print(records)
    print("Ben stays before Dee: records swap only when a score is strictly")
    print("greater, so tied records never pass each other. The sort is stable.")

    example("P4: name the Big O")
    print("  a. O(N): N + N = 2N steps")
    print("  b. O(N^2): N x N steps")
    print("  c. O(N): 10 x N steps, and 10 is a constant")
    print("  d. O(log N): n is halved on every pass")

    example("P5: a nearly sorted list - insertion sort versus selection sort")
    nearly = list(range(1000))
    nearly[500], nearly[501] = nearly[501], nearly[500]
    print(f"insertion sort comparisons: {insertion_sort(nearly[:]):,}",
          "(999 passes, plus 1 swap for the 1 inversion)")
    print(f"selection sort comparisons: {selection_sort(nearly[:]):,}",
          "(always N(N - 1)/2)")

    example("P6: binary search traces")
    values = [4, 9, 15, 23, 31, 42, 56, 68, 77]
    print("Find 23:")
    binary_search(values, 23, show=True)
    print("Find 60:")
    binary_search(values, 60, show=True)

    example("P7: partition [8, 3, 6, 1, 4]")
    numbers = [8, 3, 6, 1, 4]
    h = partition(numbers, 0, 4, show=True)
    print("low", numbers[:h + 1], "| high", numbers[h + 1:],
          f"| the pivot 6 ended at index {numbers.index(6)}, not at h = {h}")

    example("P8: merge sort [7, 2, 6, 1, 4]")
    numbers = [7, 2, 6, 1, 4]
    merge_sort(numbers, 0, len(numbers) - 1, show=True)

    example("P9: which algorithm, and why?")
    print("  a. Linear search: the list is unsorted, and we test a condition")
    print("     (amount > 500) rather than look for one exact key.")
    print("  b. Binary search: at most", (30_000).bit_length(),
          "steps per lookup on 30,000 sorted IDs,")
    print("     instead of up to 30,000 for linear search.")
    print("  c. One insertion-sort pass: shift the later names one place, O(N).")
    print("     In Python, bisect.insort finds the spot with binary search,")
    print("     then inserts the name there.")
    print("  d. Merge sort: O(N log N) even in the worst case, and stable.")
    print("  e. Selection sort: at most N - 1 = 19 swaps (box moves), even though")
    print("     it makes N(N - 1)/2 = 190 weighings.")

    example("P10: N = 1,000, computed by this chapter's code")
    n = 1000
    print(f"  a. selection sort comparisons:      {selection_sort(list(range(n))):,}")
    print(f"  b. insertion sort, sorted input:    {insertion_sort(list(range(n))):,}")
    print(f"  c. binary search, worst-case steps: {n.bit_length()}")
    print(f"  d. merge sort, levels of splitting: {merge_sort_levels(n)}")


# =============================================================================
# RUNNING THE LESSONS
# =============================================================================
LESSONS = {"16.1": lesson_16_1, "16.2": lesson_16_2, "16.3": lesson_16_3,
           "16.4": lesson_16_4, "16.5": lesson_16_5, "16.6": lesson_16_6,
           "16.7": lesson_16_7, "16.8": lesson_16_8, "16.9": lesson_16_9,
           "guide": lesson_guide, "practice": lesson_practice}


def main():
    choice = sys.argv[1] if len(sys.argv) > 1 else SECTION_TO_RUN
    if choice == "all":
        for lesson in LESSONS.values():
            lesson()
    elif choice in LESSONS:
        LESSONS[choice]()
    else:
        sys.exit(f"Unknown section {choice!r}. Choose one of: all, "
                 + ", ".join(LESSONS))


if __name__ == "__main__":
    main()
