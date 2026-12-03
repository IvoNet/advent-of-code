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
from collections import abc
import os
import sys
import unittest
from pathlib import Path

import pyperclip
from ivonet.decorators import debug
from ivonet.decorators import timer
from ivonet.files import read_rows
from ivonet.iter import ints
from ivonet.search import connected_components

collections.Callable = abc.Callable  # type: ignore
sys.dont_write_bytecode = True

DEBUG = True


# noinspection DuplicatedCode
def p(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


DIRECTIONS = [(0, 1), (1, 0), (0, -1), (-1, 0)]


def find_all_areas(grid) -> list[set[tuple[int, int]]]:
    """All the areas (regions) of the garden: connected cells (left, right, up, down) with the same plant."""
    rows, cols = len(grid), len(grid[0])

    def same_plant_neighbours(cell):
        r, c = cell
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == grid[r][c]:
                yield nr, nc

    cells = ((r, c) for r in range(rows) for c in range(cols) if grid[r][c] != ' ')
    return connected_components(cells, same_plant_neighbours)


def fences(area):
    """Every piece of fence around an area as (cell, outward direction).

    A cell needs a piece of fence on every side that does not border a cell of the same area.
    The number of pieces is the perimeter of the area.
    """
    return {((r, c), (dr, dc)) for r, c in area for dr, dc in DIRECTIONS if (r + dr, c + dc) not in area}


def calc_sides(area_fences):
    """
    Calculates the number of unique sides of the perimeter of an area in a grid.

    Pieces of fence facing the same direction that are next to each other (perpendicular to
    that direction) form one side, so the sides are the connected groups of fence pieces.
    """

    def same_side_neighbours(fence):
        (r, c), (dr, dc) = fence
        for neighbour in (((r + dc, c + dr), (dr, dc)), ((r - dc, c - dr), (dr, dc))):
            if neighbour in area_fences:
                yield neighbour

    return len(connected_components(area_fences, same_side_neighbours))


@debug
@timer
def part_1(source) -> int | None:
    """Ooof I think this might be a modified bfs for finding the longest path in stead of the shortest"""
    areas = find_all_areas(source)
    answer = 0
    for area in areas:
        r, c = next(iter(area))
        area_size, perimeter = len(area), len(fences(area))
        p(f"A region of {source[r][c]} plants with price {area_size} * {perimeter} = {area_size * perimeter}")
        answer += area_size * perimeter
    pyperclip.copy(str(answer))
    return answer


@debug
@timer
def part_2(source) -> int | None:
    answer = 0
    areas = find_all_areas(source)
    p(areas)
    for area in areas:
        sides = calc_sides(fences(area))
        answer += sides * len(area)

    pyperclip.copy(str(answer))
    return answer


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1(self) -> None:
        self.assertEqual(1930, part_1(self.test_source))

    def test_part_1(self) -> None:
        self.assertEqual(1450422, part_1(self.source))

    def test_example_data_part_2(self) -> None:
        self.assertEqual(1206, part_2(self.test_source))

    def test_part_2(self) -> None:
        self.assertEqual(906606, part_2(self.source))

    def setUp(self) -> None:
        print()
        folder = os.path.dirname(os.path.realpath(__file__))
        day = f"{str(ints(Path(__file__).name)[0]).zfill(2)}"
        self.source = read_rows(f"{folder}/day_{day}.input")
        self.test_source = read_rows(f"{folder}/test_{day}.input")


if __name__ == '__main__':
    unittest.main()
