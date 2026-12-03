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
import os
import sys
import unittest
from collections import abc
from pathlib import Path

import pyperclip
from ivonet.decorators import debug
from ivonet.decorators import timer
from ivonet.files import read_rows
from ivonet.grid import Location
from ivonet.iter import ints
from ivonet.search import all_shortest_paths, dijkstra, node_to_path

collections.Callable = abc.Callable  # type: ignore
sys.dont_write_bytecode = True

DEBUG = True


# noinspection DuplicatedCode
def p(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


DIRECTIONS = [
    Location(-1, 0),  # north
    Location(0, 1),  # east
    Location(1, 0),  # south
    Location(0, -1)  # west
]  # north (0), east (1), south (2), west (3)

EAST = 1  # the reindeer starts facing east


def visualize(grid, path):
    if DEBUG:
        for r, c in path:
            grid[r][c] = "O"
        for row in grid:
            print("".join(row))


def parse(source):
    grid = []
    start = None
    end = None
    for r, row in enumerate(source):
        grid.append(list(row))
        if "S" in row:
            start = Location(r, row.index("S"))
        if "E" in row:
            end = Location(r, row.index("E"))
    return grid, start, end


def reindeer_moves(grid):
    """The successors of a (location, direction) state with the cost of the move.

    The reindeer can move forward (cost 1) if it does not walk into a wall
    or turn left or right in place (cost 1000).
    """

    def moves(state):
        loc, direction = state
        forward = loc + DIRECTIONS[direction]
        if 0 <= forward.row < len(grid) and 0 <= forward.col < len(grid[0]) and grid[forward.row][forward.col] != '#':
            yield (forward, direction), 1
        yield (loc, (direction + 1) % 4), 1000  # right
        yield (loc, (direction + 3) % 4), 1000  # left

    return moves


@debug
@timer
def part_1(source) -> int | None:
    grid, start, end = parse(source)
    node = dijkstra((start, EAST), lambda state: state[0] == end, reindeer_moves(grid))
    visualize(grid, {loc for loc, _ in node_to_path(node)})
    answer = node.cost
    pyperclip.copy(str(answer))
    return answer


@debug
@timer
def part_2(source) -> int | None:
    grid, start, end = parse(source)
    _, best_paths = all_shortest_paths((start, EAST), lambda state: state[0] == end, reindeer_moves(grid))
    # all the tiles that are part of at least one of the best paths
    all_coords = {loc for path in best_paths for loc, _ in path}
    visualize(grid, all_coords)
    answer = len(all_coords)
    pyperclip.copy(str(answer))
    return answer


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1(self) -> None:
        self.assertEqual(7036, part_1(self.test_source))

    def test_example_data_part_1a(self) -> None:
        self.assertEqual(11048, part_1(self.test_source_1))

    def test_part_1(self) -> None:
        self.assertEqual(92432, part_1(self.source))

    def test_example_data_part_2(self) -> None:
        self.assertEqual(45, part_2(self.test_source))

    def test_example_data_part_2a(self) -> None:
        self.assertEqual(64, part_2(self.test_source_1))

    def test_part_2(self) -> None:
        self.assertEqual(458, part_2(self.source))

    def setUp(self) -> None:
        print()
        folder = os.path.dirname(os.path.realpath(__file__))
        day = f"{str(ints(Path(__file__).name)[0]).zfill(2)}"
        self.source = read_rows(f"{folder}/day_{day}.input")
        self.test_source = read_rows(f"{folder}/test_{day}.input")
        self.test_source_1 = read_rows(f"{folder}/test_{day}_1.input")


if __name__ == '__main__':
    unittest.main()
