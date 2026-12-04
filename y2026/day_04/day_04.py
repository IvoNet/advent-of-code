#!/usr/bin/env python3
#  -*- coding: utf-8 -*-
from __future__ import annotations

__author__ = "Ivo Woltring"
__copyright__ = "Copyright (c) 2023 Ivo Woltring"
__license__ = "Apache 2.0"
__doc__ = """
If a part of the code is not part of the post it is probably 
code I found reusable and I may have moved it to my 'ivonet' library.
you can find that here: https://github.com/IvoNet/advent-of-code/tree/master/ivonet
"""

import collections
import sys
import unittest
from pathlib import Path

import pyperclip
from ivonet.decorators import debug
from ivonet.decorators import timer
from ivonet.files import read_rows
from ivonet.iter import ints

collections.Callable = collections.abc.Callable  # type: ignore
sys.dont_write_bytecode = True

DEBUG = True
ENABLE_PCOPY = False


# noinspection DuplicatedCode
def p(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


def _minimum_instruction_count(barcode: str) -> int:
    """Find the shortest repeating instructions compatible with a barcode."""
    for period in range(1, len(barcode) + 1):
        instructions = [None] * period
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            position = index % period
            if instructions[position] is not None and instructions[position] != color:
                break
            instructions[position] = color
        else:
            return period
    return 0


@debug
@timer
def part_1(source) -> int | None:
    """Return the total minimum instructions needed to reproduce the barcodes.

    For each barcode, test repeating instruction sequences from shortest to
    longest. Unknown colors do not constrain the sequence; known colors at the
    same repeated position must match. Add the first valid sequence length for
    each barcode to the total.
    """
    answer = 0
    for barcode in source:
        answer += _minimum_instruction_count(barcode)

    if ENABLE_PCOPY:
        pyperclip.copy(str(answer))
    return answer


@debug
@timer
def part_2(source) -> int | None:
    """Return the shortest instruction sequence for all lines joined together."""
    answer = _minimum_instruction_count("".join(source))
    if ENABLE_PCOPY:
        pyperclip.copy(str(answer))
    return answer


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1(self) -> None:
        self.assertEqual(16, part_1(self.test_source_1))

    def test_part_1(self) -> None:
        self.assertEqual(7995, part_1(self.source))

    def test_example_data_part_2(self) -> None:
        self.assertEqual(16, part_2(self.test_source_2))

    def test_part_2(self) -> None:
        self.assertEqual(1813, part_2(self.source))

    def setUp(self) -> None:
        print()
        folder = Path(__file__).resolve().parent
        day = f"{ints(Path(__file__).stem)[0]:02}"
        self.source = read_rows(f"{folder}/day_{day}.input")
        self.test_source_1 = read_rows(f"{folder}/test_{day}_1.input")
        self.test_source_2 = read_rows(f"{folder}/test_{day}_2.input")


if __name__ == '__main__':
    unittest.main()
