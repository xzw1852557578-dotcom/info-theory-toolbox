"""Huffman coding acceptance tests."""

from math import log2

import pytest


def test_course_example():
    from huffman.huffman import build_code

    weights = dict(zip("ABCDE", (0.4, 0.3, 0.15, 0.1, 0.05)))
    codes = build_code(weights)
    lengths = [len(codes[symbol]) for symbol in weights]
    assert lengths == [1, 2, 3, 4, 4]
    average = sum(weight * length for weight, length in zip(weights.values(), lengths))
    entropy = -sum(weight * log2(weight) for weight in weights.values())
    assert average == pytest.approx(2.05)
    assert entropy / average == pytest.approx(0.980, abs=0.0005)


def test_empty_codebook():
    from huffman.huffman import build_code

    assert build_code({}) == {}


def test_single_symbol_code_length():
    from huffman.huffman import build_code

    assert len(build_code({"A": 4})["A"]) == 1
