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


def encode(text, codes):
    """Encode the text with the given codebook."""
    return "".join(codes[symbol] for symbol in text)


def decode(bits, codes):
    """Decode a complete binary stream with the given codebook."""
    symbols = {code: symbol for symbol, code in codes.items()}
    prefixes = {code[:i] for code in symbols for i in range(1, len(code))}
    text = []
    prefix = ""
    for bit in bits:
        prefix += bit
        if prefix in symbols:
            text.append(symbols[prefix])
            prefix = ""
        elif prefix not in prefixes:
            raise ValueError("Bit stream does not match the codebook")
    if prefix:
        raise ValueError("Incomplete final codeword")
    return "".join(text)
