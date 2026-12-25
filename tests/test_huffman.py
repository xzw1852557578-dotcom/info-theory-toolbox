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


@pytest.mark.parametrize("original", ["ABACABAD", "", "AAAA", "信息论😀信息"])
def test_roundtrip(original):
    from collections import Counter

    from huffman.huffman import build_code, decode, encode

    codes = build_code(Counter(original))
    bits = encode(original, codes)
    assert decode(bits, codes) == original


@pytest.mark.parametrize("bits", ["1", "x", "01x"])
def test_invalid_stream(bits):
    from huffman.huffman import decode

    with pytest.raises(ValueError):
        decode(bits, {"A": "0", "B": "10", "C": "11"})


def test_read_text_frequencies(tmp_path):
    from huffman.huffman import read_text_frequencies

    source = tmp_path / "sample.txt"
    original = "A\r\nA汉"
    source.write_bytes(original.encode("utf-8"))
    text, frequencies = read_text_frequencies(source)
    assert text == original
    assert frequencies == {"A": 2, "\r": 1, "\n": 1, "汉": 1}


@pytest.mark.parametrize("codes", [
    {"A": "0", "B": "00"},
    {"A": "0", "B": "0"},
    {"A": ""},
    {"A": "x"},
])
def test_invalid_codebook(codes):
    from huffman.huffman import decode

    with pytest.raises(ValueError):
        decode("00", codes)


def test_equal_weights_produce_prefix_free_codes():
    from huffman.huffman import build_code, decode, encode

    codes = build_code(dict.fromkeys("ABCDE", 1))
    for symbol, code in codes.items():
        assert all(not other.startswith(code)
                   for key, other in codes.items() if key != symbol)
    assert decode(encode("ABCDE", codes), codes) == "ABCDE"
