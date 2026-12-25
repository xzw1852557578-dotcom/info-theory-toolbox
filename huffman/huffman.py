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
    if len(symbols) != len(codes) or any(not code or set(code) - {"0", "1"} for code in symbols):
        raise ValueError("Codewords must be unique, nonempty binary strings")
    prefixes = {code[:i] for code in symbols for i in range(1, len(code))}
    if prefixes.intersection(symbols):
        raise ValueError("The codebook is not prefix-free")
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


def read_text_frequencies(path):
    """Read UTF-8 text without altering its line endings."""
    from collections import Counter
    from pathlib import Path

    with Path(path).open(encoding="utf-8", newline="") as source:
        text = source.read()
    return text, Counter(text)


def main():
    """Show the codebook and verify a text file can be decoded."""
    import argparse

    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("path", help="Path to a UTF-8 text file")
    args = parser.parse_args()
    text, frequencies = read_text_frequencies(args.path)
    codes = build_code(frequencies)
    bits = encode(text, codes)
    for symbol, frequency in frequencies.items():
        print(f"{ascii(symbol)}: {frequency} -> {codes[symbol]}")
    if decode(bits, codes) != text:
        raise RuntimeError("Decoded text differs from input")
    print(f"Symbols: {len(text)}, encoded bits: {len(bits)}, round-trip: OK")


if __name__ == "__main__":
    main()
