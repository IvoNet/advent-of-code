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
from files import read_ints
from ivonet.decorators import debug
from ivonet.decorators import timer
from ivonet.iter import ints

collections.Callable = collections.abc.Callable  # type: ignore
sys.dont_write_bytecode = True

DEBUG = True
ENABLE_PCOPY = True


# noinspection DuplicatedCode
def p(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


@debug
@timer
def part_1(source) -> int | None:
    most_common = collections.Counter(source).most_common(3)
    answer = most_common[0][0] * most_common[1][0] * most_common[2][0]

    if ENABLE_PCOPY:
        pyperclip.copy(str(answer))
    return answer


@debug
@timer
def part_2(source) -> int | None:
    least_common = sorted(collections.Counter(source).items(), key=lambda item: item[1])[:3]
    answer = least_common[0][0] * least_common[1][0] * least_common[2][0]

    if ENABLE_PCOPY:
        pyperclip.copy(str(answer))
    return answer


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1(self) -> None:
        self.assertEqual(186276, part_1(self.test_source))

    def test_part_1(self) -> None:
        self.assertEqual(118738980, part_1(self.source))

    def test_example_data_part_2(self) -> None:
        self.assertEqual(193050, part_2(self.test_source))

    def test_part_2(self) -> None:
        self.assertEqual(151461720, part_2(self.source))

    def setUp(self) -> None:
        print()
        folder = Path(__file__).resolve().parent
        day = f"{ints(Path(__file__).stem)[0]:02}"
        self.source = read_ints(f"{folder}/day_{day}.input")
        self.test_source = read_ints(f"{folder}/test_{day}.input")


if __name__ == '__main__':
    unittest.main()
