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
import unittest
from pathlib import Path
from typing import NamedTuple

import pyperclip
import sys
from ivonet.decorators import debug
from ivonet.decorators import timer
from ivonet.files import read_rows
from ivonet.iter import ints
from ivonet.search import dijkstra

collections.Callable = collections.abc.Callable  # type: ignore
sys.dont_write_bytecode = True

DEBUG = True


# noinspection DuplicatedCode
def p(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


NUMERIC_KEYPAD = [
    ["7", "8", "9"],
    ["4", "5", "6"],
    ["1", "2", "3"],
    [" ", "0", "A"]  # gap, 0, Activate
]

DIRECTIONAL_KEYPAD = [
    [" ", "^", "A"],  # gap, Up Activate
    ["<", "v", ">"],  # Left, Down, Right
]


def get_key(pad, p1):
    r, c = p1
    if not (0 <= r < len(pad) and 0 <= c < len(pad[r])):
        return None
    if pad[r][c] == ' ':
        return None
    return pad[r][c]


def apply_pad(pad, p, move):
    r, c = p
    if move == 'A':
        return (r, c), get_key(pad, p)
    if move == '<':
        return (r, c - 1), None
    if move == '^':
        return (r - 1, c), None
    if move == '>':
        return (r, c + 1), None
    if move == 'v':
        return (r + 1, c), None


def loc(pad, key):
    for r, row in enumerate(pad):
        for c, col in enumerate(row):
            if col == key:
                return r, c
    return None


def get_numeric_loc(key):
    return loc(NUMERIC_KEYPAD, key)


def get_direction_loc(key):
    return loc(DIRECTIONAL_KEYPAD, key)


class Cost(NamedTuple):
    distance: int
    start: str
    end: str


class RendeerClassStarship:

    def __init__(self, source, robots=2):
        self.source = source
        self.memory = {}
        self.robots = robots
        self.directions = "^<v>A"
        self.start_positions = {key: get_direction_loc(key) for key in
                                self.directions}  # cheaper than calling get_direction_loc every time

    def presses(self, pad, start, target, robots):
        """The minimal number of button presses (by you) needed to type the target on the pad.

        Dijkstra over the state (position on the pad, last move, output so far). The cost of a move
        is the number of presses it takes on your own keypad through the `robots` directional keypads
        in between. States on the gap or with an output that is not the start of the target are skipped.
        """

        def successors(state):
            position, previous_move, output = state
            for move in self.directions:
                new_position, key = apply_pad(pad, position, move)
                new_output = output + key if key is not None else output
                if get_key(pad, new_position) is not None and target.startswith(new_output):
                    yield (new_position, move, new_output), self.extra_robots_cost(move, previous_move, robots)

        return dijkstra((start, 'A', ''), lambda state: state[2] == target, successors).cost

    def code_cost(self, code):
        """The minimal number of button presses needed to type the code on the numeric keypad."""
        return self.presses(NUMERIC_KEYPAD, get_numeric_loc("A"), code, self.robots)

    def extra_robots_cost(self, direction, previous_direction, robots):
        """The number of presses (by you) it takes to press `direction` on a directional keypad
        when that keypad was last used to press `previous_direction`, with `robots` directional keypads in between.
        """
        key = (direction, previous_direction, robots)
        if key in self.memory:
            return self.memory[key]
        if robots == 0:
            return 1
        self.memory[key] = self.presses(DIRECTIONAL_KEYPAD, self.start_positions[previous_direction], direction,
                                        robots - 1)
        return self.memory[key]

    def process(self):
        answer = 0
        for line in self.source:
            sol = self.code_cost(line)
            answer += sol * ints(line)[0]
        return answer


@debug
@timer
def part_1(source) -> int | None:
    rcs = RendeerClassStarship(source, 2)
    answer = rcs.process()
    pyperclip.copy(str(answer))
    return answer


@debug
@timer
def part_2(source) -> int | None:
    rcs = RendeerClassStarship(source, 25)
    answer = rcs.process()
    pyperclip.copy(str(answer))
    return answer


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1(self) -> None:
        self.assertEqual(126384, part_1(self.test_source))

    def test_part_1(self) -> None:
        self.assertEqual(215374, part_1(self.source))

    def test_part_2(self) -> None:
        self.assertEqual(260586897262600, part_2(self.source))

    def setUp(self) -> None:
        print()
        folder = Path(__file__).resolve().parent
        day = f"{ints(Path(__file__).stem)[0]:02}"
        self.source = read_rows(f"{folder}/day_{day}.input")
        self.test_source = read_rows(f"{folder}/test_{day}.input")


if __name__ == '__main__':
    unittest.main()
