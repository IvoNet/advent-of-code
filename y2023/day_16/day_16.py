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
from pathlib import Path

from ivonet.files import read_rows
from ivonet.iter import ints
from ivonet.search import bfs_distances

collections.Callable = collections.abc.Callable  # type: ignore
sys.dont_write_bytecode = True

DEBUG = True

DIRECTIONS: dict[str, tuple[int, int]] = {
    "right": (0, 1),  # right
    "up": (-1, 0),  # up
    "left": (0, -1),  # left
    "down": (1, 0),  # down
}


# noinspection DuplicatedCode
def _(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


class FloorWillBeLava(object):
    EMPTY = "."
    FORE_MIRROR = "/"
    BACK_MIRROR = "\\"
    V_SPLITTER = "|"
    H_SPLITTER = "-"
    RIGHT = "right"
    UP = "up"
    LEFT = "left"
    DOWN = "down"

    MIRROR_REFLECTIONS = {
        (RIGHT, FORE_MIRROR): UP,
        (UP, FORE_MIRROR): RIGHT,
        (LEFT, FORE_MIRROR): DOWN,
        (DOWN, FORE_MIRROR): LEFT,
        (RIGHT, BACK_MIRROR): DOWN,
        (UP, BACK_MIRROR): LEFT,
        (LEFT, BACK_MIRROR): UP,
        (DOWN, BACK_MIRROR): RIGHT,
    }

    def __init__(self, source: list[str]) -> None:
        self.source: list[str] = source
        self.grid: list[str] = source
        self.height: int = len(self.grid)
        self.width: int = len(self.grid[0])
        self.best_energized: set[tuple[int, int]] = set()
        self.energized: set[tuple[int, int]] = set()

    def __is_valid(self, row: int, col: int) -> bool:
        return 0 <= row < self.height and 0 <= col < self.width

    def _is_out_of_bounds(self, row: int, col: int) -> bool:
        return not self.__is_valid(row, col)

    def beam_successors(self, beam: tuple[int, int, str]) -> list[tuple[int, int, str]]:
        """
        The beams one step further: the beam moves one tile in its direction and the tile it lands on
        decides what happens next.

        - an empty tile or a splitter hit on its pointy end lets the beam continue in the same direction
        - a mirror (fore mirror or back mirror) reflects the beam into a new direction
        - a splitter hit on its flat side splits the beam into two beams going in the perpendicular directions

        Args:
            beam (tuple[int, int, str]): The (row, column, direction) of the beam.

        Returns:
            list[tuple[int, int, str]]: The (row, column, direction) of the resulting beams (empty when the beam
            leaves the grid).
        """
        row, col, direction = beam
        row += DIRECTIONS[direction][0]
        col += DIRECTIONS[direction][1]

        if self._is_out_of_bounds(row, col):
            _(f"Out of bounds: {row}, {col}")
            return []

        current_tile = self.grid[row][col]

        if current_tile == self.V_SPLITTER and direction in [self.LEFT, self.RIGHT]:
            return [(row, col, self.UP), (row, col, self.DOWN)]

        if current_tile == self.H_SPLITTER and direction in [self.UP, self.DOWN]:
            return [(row, col, self.LEFT), (row, col, self.RIGHT)]

        if current_tile in [self.FORE_MIRROR, self.BACK_MIRROR]:
            direction = self.MIRROR_REFLECTIONS[(direction, current_tile)]

        return [(row, col, direction)]

    def bfs(self, start: tuple[int, int] = (0, -1), start_direction: str = "right") -> int:
        """
        Performs a Breadth First Search (BFS) from a given starting position and direction on the grid.

        The states of the search are the beams (row, column, direction), see `beam_successors` for how
        the different types of tiles (empty, fore mirror, back mirror, vertical splitter, horizontal splitter)
        change the direction of a beam. The search continues until all reachable beams from the starting
        position have been explored.

        Args:
           start (tuple[int, int], optional): The starting position for the bfs. Defaults to (0, -1)
              Note that the starting point is just outside the grid as we first do a step and then continue..
           start_direction (str, optional): The initial direction of the bfs. Defaults to "right".

        Returns:
           int: The number of tiles that can be energized from the starting position.
       """
        beams = bfs_distances((*start, start_direction), self.beam_successors)
        self.energized = {(row, col) for row, col, _ in beams if self.__is_valid(row, col)}
        return len(self.energized)

    def energize(self) -> int:
        """
        Initiates the process of energizing the tiles on the grid.

        The method starts a breadth-first search (bfs) from the top-left corner of the grid (position (0, -1))
        with the initial direction being towards the right. The bfs takes into account the different types of
        tiles (empty, fore mirror, back mirror, vertical splitter, horizontal splitter) and their effects on
        the direction of the bfs.

        Returns:
            int: The number of tiles that can be energized from the starting position.
        """
        return self.bfs(start=(0, -1), start_direction=self.RIGHT)

    def best_config(self):
        """
        Calculates the maximum number of tiles that can be energized from any starting position on the grid's perimeter.

        The method iterates over all possible starting positions on the perimeter of the grid (top, bottom, left, right)
        and performs a breadth-first search (bfs) from each position. The direction of the bfs is always towards the center
        of the grid. The bfs takes into account the different types of tiles (empty, fore mirror, back mirror, vertical splitter,
        horizontal splitter) and their effects on the direction of the bfs.

        Returns:
            int: The maximum number of tiles that can be energized from any starting position on the grid's perimeter.
        """
        max_val = 0
        self.best_energized = set()

        for c in range(self.width):
            current = self.bfs((-1, c), self.DOWN)
            if current > max_val:
                max_val = current
                self.best_energized = self.energized
            current = self.bfs((self.height, c), self.UP)
            if current > max_val:
                max_val = current
                self.best_energized = self.energized

        for r in range(self.height):
            current = self.bfs((r, -1), self.RIGHT)
            if current > max_val:
                max_val = current
                self.best_energized = self.energized
            current = self.bfs((r, self.width), self.LEFT)
            if current > max_val:
                max_val = current
                self.best_energized = self.energized
        return max_val

    def __str__(self) -> str:
        if not self.best_energized:
            self.best_config()
        grid = [list(row) for row in self.source]
        for row, col in self.best_energized:
            if grid[row][col] == self.EMPTY:
                grid[row][col] = "#"
        return "\n".join("".join(row) for row in grid)


def part_1(grid: list[str]) -> int:
    lava = FloorWillBeLava(grid)
    energize = lava.energize()
    _(lava)
    return energize


def part_2(grid: list[str]) -> int:
    lava = FloorWillBeLava(grid)
    answer = lava.best_config()
    _(lava)
    return answer


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1(self) -> None:
        self.assertEqual(46, part_1(self.test_source))

    def test_part_1(self) -> None:
        self.assertEqual(6795, part_1(self.source))

    def test_example_data_part_2(self) -> None:
        self.assertEqual(51, part_2(self.test_source))

    def test_part_2(self) -> None:
        self.assertEqual(7154, part_2(self.source))

    def setUp(self) -> None:
        _()
        folder = os.path.dirname(os.path.realpath(__file__))
        day = f"{str(ints(Path(__file__).name)[0]).zfill(2)}"
        self.source = read_rows(f"{folder}/day_{day}.input")
        self.test_source = read_rows(f"{folder}/test_{day}.input")


if __name__ == '__main__':
    unittest.main()
