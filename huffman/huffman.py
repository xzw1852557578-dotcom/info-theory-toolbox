"""Build and use binary Huffman codes."""

from heapq import heapify, heappop, heappush
from itertools import count
from math import isfinite


def build_code(freq):
    """Return a binary code for each symbol with a positive, finite weight."""
    order = count()
    heap = []
    for symbol, weight in freq.items():
        if not isfinite(weight) or weight <= 0:
            raise ValueError("Symbol weights must be positive and finite")
        heap.append((weight, next(order), symbol))
    if not heap:
        return {}
    heapify(heap)

    while len(heap) > 1:
        left_weight, _, left = heappop(heap)
        right_weight, _, right = heappop(heap)
        heappush(heap, (left_weight + right_weight, next(order), (left, right)))

    codes = {}
    pending = [(heap[0][2], "")]
    while pending:
        node, prefix = pending.pop()
        if isinstance(node, tuple):
            left, right = node
            pending.extend(((right, prefix + "1"), (left, prefix + "0")))
        else:
            codes[node] = prefix or "0"
    return codes
