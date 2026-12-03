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
from ivonet.grid import count_squares
from ivonet.iter import ints

collections.Callable = collections.abc.Callable  # type: ignore
sys.dont_write_bytecode = True

DEBUG = True
ENABLE_PCOPY = False


# noinspection DuplicatedCode
def p(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


@debug
@timer
def part_1(source) -> int | None:
    """Count axis-aligned squares with trees on all four corners."""
    answer = count_squares(source, "#")

    if ENABLE_PCOPY:
        pyperclip.copy(str(answer))
    return answer


@debug
@timer
def part_2(source) -> int | None:
    """Count squares with trees on all four corners, at any rotation.

    See ``ivonet.grid.squares`` for an explanation of the algorithm.
    """
    answer = count_squares(source, "#", rotated=True)

    if ENABLE_PCOPY:
        pyperclip.copy(str(answer))
    return answer


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1a(self) -> None:
        self.assertEqual(1, part_1(self.test_source_1))

    def test_example_data_part_1b(self) -> None:
        self.assertEqual(2, part_1(self.test_source_2))

    def test_example_data_part_1c(self) -> None:
        self.assertEqual(2, part_1(self.test_source_3))

    def test_example_data_part_1d(self) -> None:
        self.assertEqual(5, part_1(self.test_source_4))

    def test_example_data_part_1e(self) -> None:
        self.assertEqual(30, part_1(self.test_source_5))

    def test_part_1(self) -> None:
        self.assertEqual(374, part_1(self.source))

    def test_example_data_part_2a(self) -> None:
        self.assertEqual(1, part_2(self.test_source_6))

    def test_example_data_part_2b(self) -> None:
        self.assertEqual(1, part_2(self.test_source_7))

    def test_example_data_part_2c(self) -> None:
        self.assertEqual(6, part_2(self.test_source_8))

    def test_example_data_part_2d(self) -> None:
        self.assertEqual(5, part_2(self.test_source_9))

    def test_example_data_part_2e(self) -> None:
        self.assertEqual(196, part_2(self.test_source_10))

    def test_part_2(self) -> None:
        self.assertEqual(1920, part_2(self.source))

    def setUp(self) -> None:
        print()
        folder = Path(__file__).resolve().parent
        day = f"{ints(Path(__file__).stem)[0]:02}"
        self.source = read_rows(f"{folder}/day_{day}.input")
        self.test_source_1 = read_rows(f"{folder}/test_{day}_1.input")
        self.test_source_2 = read_rows(f"{folder}/test_{day}_2.input")
        self.test_source_3 = read_rows(f"{folder}/test_{day}_3.input")
        self.test_source_4 = read_rows(f"{folder}/test_{day}_4.input")
        self.test_source_5 = read_rows(f"{folder}/test_{day}_5.input")
        self.test_source_6 = read_rows(f"{folder}/test_{day}_6.input")
        self.test_source_7 = read_rows(f"{folder}/test_{day}_7.input")
        self.test_source_8 = read_rows(f"{folder}/test_{day}_8.input")
        self.test_source_9 = read_rows(f"{folder}/test_{day}_9.input")
        self.test_source_10 = read_rows(f"{folder}/test_{day}_10.input")


if __name__ == '__main__':
    unittest.main()
