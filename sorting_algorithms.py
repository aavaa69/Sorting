"""
Sorting Algorithms Module
=========================
Generator-based sorting algorithms for visualization.
Each algorithm yields (array, comparisons, swaps, highlighted, sorted_indices, label)
after each meaningful step.

  - array:          current state of the list
  - comparisons:    running comparison count
  - swaps:          running swap count
  - highlighted:    dict of index -> color_key for highlighting
                    color_keys: 'compare', 'swap', 'pivot', 'min', 'active', 'eliminated'
  - sorted_indices: set of indices known to be in final position
  - label:          short text describing the current operation
"""

import random
import copy


# ──────────────────────────────────────────────
#  Bubble Sort
# ──────────────────────────────────────────────
def bubble_sort(arr):
    a = list(arr)
    n = len(a)
    comps = swaps = 0
    sorted_idx = set()

    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            comps += 1
            yield a, comps, swaps, {j: 'compare', j + 1: 'compare'}, sorted_idx, f"Comparing {a[j]} and {a[j+1]}"
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
                swapped = True
                yield a, comps, swaps, {j: 'swap', j + 1: 'swap'}, sorted_idx, f"Swapped {a[j]} and {a[j+1]}"
        sorted_idx.add(n - 1 - i)
        if not swapped:
            sorted_idx.update(range(n - i))
            break

    sorted_idx.update(range(n))
    yield a, comps, swaps, {}, sorted_idx, "Bubble Sort complete"


# ──────────────────────────────────────────────
#  Selection Sort
# ──────────────────────────────────────────────
def selection_sort(arr):
    a = list(arr)
    n = len(a)
    comps = swaps = 0
    sorted_idx = set()

    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            comps += 1
            yield a, comps, swaps, {j: 'compare', min_idx: 'min', i: 'active'}, sorted_idx, f"Comparing {a[j]} with min {a[min_idx]}"
            if a[j] < a[min_idx]:
                min_idx = j

        if min_idx != i:
            a[i], a[min_idx] = a[min_idx], a[i]
            swaps += 1
            yield a, comps, swaps, {i: 'swap', min_idx: 'swap'}, sorted_idx, f"Swapped {a[i]} and {a[min_idx]}"
        sorted_idx.add(i)

    sorted_idx.add(n - 1)
    yield a, comps, swaps, {}, sorted_idx, "Selection Sort complete"


# ──────────────────────────────────────────────
#  Insertion Sort
# ──────────────────────────────────────────────
def insertion_sort(arr):
    a = list(arr)
    n = len(a)
    comps = swaps = 0
    sorted_idx = {0}

    for i in range(1, n):
        key = a[i]
        j = i - 1
        yield a, comps, swaps, {i: 'active'}, sorted_idx, f"Inserting {key}"
        while j >= 0:
            comps += 1
            yield a, comps, swaps, {j: 'compare', j + 1: 'active'}, sorted_idx, f"Comparing {key} with {a[j]}"
            if a[j] > key:
                a[j + 1] = a[j]
                swaps += 1
                yield a, comps, swaps, {j: 'swap', j + 1: 'swap'}, sorted_idx, f"Shifted {a[j + 1]}"
                j -= 1
            else:
                break
        a[j + 1] = key
        sorted_idx.add(i)

    yield a, comps, swaps, {}, set(range(n)), "Insertion Sort complete"


# ──────────────────────────────────────────────
#  Merge Sort
# ──────────────────────────────────────────────
def merge_sort(arr):
    a = list(arr)
    n = len(a)
    state = {"comps": 0, "swaps": 0}
    sorted_idx = set()

    def merge_sort_helper(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        yield from merge_sort_helper(lo, mid)
        yield from merge_sort_helper(mid, hi)
        yield from merge(lo, mid, hi)

    def merge(lo, mid, hi):
        merged = []
        i, j = lo, mid
        while i < mid and j < hi:
            state["comps"] += 1
            yield a, state["comps"], state["swaps"], {i: 'compare', j: 'compare'}, sorted_idx, f"Merging: comparing {a[i]} and {a[j]}"
            if a[i] <= a[j]:
                merged.append(a[i])
                i += 1
            else:
                merged.append(a[j])
                j += 1
        merged.extend(a[i:mid])
        merged.extend(a[j:hi])

        for k, val in enumerate(merged):
            if a[lo + k] != val:
                state["swaps"] += 1
            a[lo + k] = val

        hl = {lo + k: 'swap' for k in range(len(merged))}
        yield a, state["comps"], state["swaps"], hl, sorted_idx, f"Merged range [{lo}..{hi - 1}]"

    yield from merge_sort_helper(0, n)
    sorted_idx.update(range(n))
    yield a, state["comps"], state["swaps"], {}, sorted_idx, "Merge Sort complete"


# ──────────────────────────────────────────────
#  Quick Sort
# ──────────────────────────────────────────────
def quick_sort(arr):
    a = list(arr)
    n = len(a)
    state = {"comps": 0, "swaps": 0}
    sorted_idx = set()

    def qs(lo, hi):
        if lo >= hi:
            if lo == hi:
                sorted_idx.add(lo)
            return
        pivot = a[hi]
        yield a, state["comps"], state["swaps"], {hi: 'pivot'}, sorted_idx, f"Pivot = {pivot}"
        i = lo
        for j in range(lo, hi):
            state["comps"] += 1
            yield a, state["comps"], state["swaps"], {j: 'compare', hi: 'pivot', i: 'active'}, sorted_idx, f"Comparing {a[j]} with pivot {pivot}"
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                state["swaps"] += 1
                yield a, state["comps"], state["swaps"], {i: 'swap', j: 'swap', hi: 'pivot'}, sorted_idx, f"Swapped {a[i]} and {a[j]}"
                i += 1
        a[i], a[hi] = a[hi], a[i]
        state["swaps"] += 1
        sorted_idx.add(i)
        yield a, state["comps"], state["swaps"], {i: 'pivot'}, sorted_idx, f"Pivot {pivot} placed at index {i}"

        yield from qs(lo, i - 1)
        yield from qs(i + 1, hi)

    yield from qs(0, n - 1)
    sorted_idx.update(range(n))
    yield a, state["comps"], state["swaps"], {}, sorted_idx, "Quick Sort complete"


# ──────────────────────────────────────────────
#  Heap Sort
# ──────────────────────────────────────────────
def heap_sort(arr):
    a = list(arr)
    n = len(a)
    comps = swaps = 0
    sorted_idx = set()

    def heapify(size, root):
        nonlocal comps, swaps
        largest = root
        left = 2 * root + 1
        right = 2 * root + 2

        if left < size:
            comps += 1
            if a[left] > a[largest]:
                largest = left
        if right < size:
            comps += 1
            if a[right] > a[largest]:
                largest = right

        if largest != root:
            a[root], a[largest] = a[largest], a[root]
            swaps += 1
            yield a, comps, swaps, {root: 'swap', largest: 'swap'}, sorted_idx, f"Heapify: swapped {a[root]} and {a[largest]}"
            yield from heapify(size, largest)
        else:
            yield a, comps, swaps, {root: 'compare'}, sorted_idx, f"Heapify: {a[root]} in place"

    # Build max heap
    for i in range(n // 2 - 1, -1, -1):
        yield from heapify(n, i)

    # Extract elements
    for i in range(n - 1, 0, -1):
        a[0], a[i] = a[i], a[0]
        swaps += 1
        sorted_idx.add(i)
        yield a, comps, swaps, {0: 'swap', i: 'swap'}, sorted_idx, f"Extracted max {a[i]}"
        yield from heapify(i, 0)

    sorted_idx.add(0)
    yield a, comps, swaps, {}, sorted_idx, "Heap Sort complete"


# ──────────────────────────────────────────────
#  Bogo Sort  (the chaotic one)
# ──────────────────────────────────────────────
def bogo_sort(arr):
    a = list(arr)
    n = len(a)
    comps = swaps = 0
    attempts = 0

    def is_sorted():
        nonlocal comps
        for i in range(len(a) - 1):
            comps += 1
            if a[i] > a[i + 1]:
                return False
        return True

    while not is_sorted():
        attempts += 1
        random.shuffle(a)
        swaps += n  # Each shuffle is roughly n swaps
        hl = {i: 'swap' for i in range(n)}
        yield a, comps, swaps, hl, set(), f"Attempt #{attempts} — shuffled!"

        # Safety valve: cap at 5000 attempts for UI responsiveness
        if attempts >= 5000:
            a.sort()
            yield a, comps, swaps, {}, set(range(n)), f"Gave up after {attempts} attempts — force sorted!"
            return

    yield a, comps, swaps, {}, set(range(n)), f"Bogo Sort complete after {attempts} shuffles!"


# ──────────────────────────────────────────────
#  Stalin Sort  (eliminate the non-conforming)
# ──────────────────────────────────────────────
def stalin_sort(arr):
    a = list(arr)
    n = len(a)
    comps = swaps = 0
    eliminated = set()
    survivors = [0]

    yield a, comps, swaps, {0: 'active'}, set(), f"Comrade {a[0]} leads the line"

    for i in range(1, n):
        comps += 1
        last_survivor = survivors[-1]
        yield a, comps, swaps, {i: 'compare', last_survivor: 'active'}, set(), f"Inspecting {a[i]} against {a[last_survivor]}"

        if a[i] >= a[last_survivor]:
            survivors.append(i)
            yield a, comps, swaps, {i: 'active'}, set(), f"{a[i]} is in order — survives!"
        else:
            eliminated.add(i)
            swaps += 1
            yield a, comps, swaps, {i: 'eliminated'}, set(), f"{a[i]} is out of order — eliminated!"

    # Build the final sorted result
    result = [a[i] for i in survivors]

    # Visualize final state: show survivors only, pack them left
    final = result + [0] * len(eliminated)
    for idx in range(len(final)):
        a[idx] = final[idx]

    survivor_set = set(range(len(result)))
    yield a, comps, swaps, {}, survivor_set, f"Stalin Sort complete — {len(result)} of {n} survived!"


# ──────────────────────────────────────────────
#  Algorithm registry
# ──────────────────────────────────────────────
ALGORITHMS = {
    "Bubble Sort":    bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort":     merge_sort,
    "Quick Sort":     quick_sort,
    "Heap Sort":      heap_sort,
    "Bogo Sort":      bogo_sort,
    "Stalin Sort":    stalin_sort,
}
