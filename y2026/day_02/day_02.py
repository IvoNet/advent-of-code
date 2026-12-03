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
ENABLE_PCOPY = True


# noinspection DuplicatedCode
def p(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


ORDER = "roygbv"


@debug
@timer
def part_1(source) -> int | None:
    answer = 0
    for color in source:
        distance = (ORDER.index(color) - answer) % len(ORDER)
        if distance == 0:
            distance = len(ORDER)
        answer += distance

    if ENABLE_PCOPY:
        pyperclip.copy(str(answer))
    return answer


@debug
@timer
def part_2(source) -> int | None:
    remaining = collections.Counter(source)
    answer = 0
    for _ in source:
        current = answer % len(ORDER)
        color = max(
            (color for color, count in remaining.items() if count),
            key=lambda color: (ORDER.index(color) - current) % len(ORDER) or len(ORDER),
        )
        distance = (ORDER.index(color) - current) % len(ORDER) or len(ORDER)
        remaining[color] -= 1
        answer += distance

    if ENABLE_PCOPY:
        pyperclip.copy(str(answer))
    return answer


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1(self) -> None:
        self.assertEqual(11, part_1(self.test_source_1))

    def test_example_data_part_1a(self) -> None:
        self.assertEqual(30, part_1(self.test_source_2))

    def test_example_data_part_1b(self) -> None:
        self.assertEqual(35, part_1(self.test_source_3))

    def test_part_1(self) -> None:
        self.assertEqual(3341, part_1(self.source))

    def test_example_data_part_2(self) -> None:
        self.assertEqual(32, part_2(self.test_source_4))

    def test_example_data_part_2a(self) -> None:
        self.assertEqual(33, part_2(self.test_source_5))

    def test_example_data_part_2v(self) -> None:
        self.assertEqual(55, part_2(self.test_source_6))

    def test_example_data_part_2b(self) -> None:
        self.assertEqual(103, part_2("roygbvroygbvroygbv"))

    def test_part_2(self) -> None:
        self.assertEqual(5497, part_2(self.source))

    def setUp(self) -> None:
        print()
        folder = Path(__file__).resolve().parent
        day = f"{ints(Path(__file__).stem)[0]:02}"
        self.source = read_rows(f"{folder}/day_{day}.input")[0]
        self.test_source_1 = read_rows(f"{folder}/test_{day}.input")[0]
        self.test_source_2 = read_rows(f"{folder}/test_{day}_1.input")[0]
        self.test_source_3 = read_rows(f"{folder}/test_{day}_2.input")[0]
        self.test_source_4 = read_rows(f"{folder}/test_{day}_3.input")[0]
        self.test_source_5 = read_rows(f"{folder}/test_{day}_4.input")[0]
        self.test_source_6 = read_rows(f"{folder}/test_{day}_5.input")[0]


if __name__ == '__main__':
    unittest.main()
