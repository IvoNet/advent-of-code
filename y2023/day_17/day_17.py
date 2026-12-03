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
from typing import Iterator

from ivonet.files import read_int_matrix
from ivonet.iter import ints
from ivonet.search import Node, dijkstra, node_to_path

DIRECTIONS = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # right, down, left, up

collections.Callable = collections.abc.Callable  # type: ignore
sys.dont_write_bytecode = True

DEBUG = False

# (row, column, index in DIRECTIONS or None at the start, steps taken in that direction)
State = tuple[int, int, int | None, int]


# noinspection DuplicatedCode
def _(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


def print_solution(solution_node: Node, source: list[list[int]]) -> None:
    if DEBUG:
        grid = [[str(element) for element in row] for row in source]
        for row, col, _, _ in node_to_path(solution_node):
            grid[row][col] = "#"
        for row in grid:
            print("".join(row))


def least_heat_loss(grid: list[list[int]], max_steps: int = 3, min_turn: int = 0) -> Node:
    """
    Finds the path with the least heat loss from the top left to the bottom right of the grid using
    the `dijkstra` search of the ivonet library.

    Parameters:
    grid (list[list[int]]): A 2D list representing the grid to be traversed. Each element in the grid represents the
                              cost in heat loss of visiting that cell.
    max_steps (int, optional): The maximum number of steps that can be taken in the same direction. Defaults to 3.
    min_turn (int, optional): The minimum number of steps that must be taken before a turn can be made
                              (or before the crucible can stop at the goal). Defaults to 0.

    Returns:
    Node: The goal node which contains the path from the start node to the goal node and the total cost.

    The state of the search is (row, column, direction, steps taken in that direction) because the allowed moves
    depend on how the crucible got to a cell and not only on the cell itself:
    - At the start there is no direction yet, so every direction is possible.
    - It can never reverse.
    - It can continue in the same direction as long as it has taken less than `max_steps` steps in that direction.
    - It can only turn after at least `min_turn` steps in the same direction.
    The cost of a move is the heat loss of the cell moved into.
    """
    height: int = len(grid)
    width: int = len(grid[0])

    def successors(state: State) -> Iterator[tuple[State, int]]:
        row, col, direction, steps = state
        for index, (direction_row, direction_col) in enumerate(DIRECTIONS):
            if direction is not None:
                if index == (direction + 2) % 4:  # reversing
                    continue
                if index == direction and steps >= max_steps:
                    continue
                if index != direction and steps < min_turn:
                    continue
            new_row, new_col = row + direction_row, col + direction_col
            if 0 <= new_row < height and 0 <= new_col < width:
                new_steps = steps + 1 if index == direction else 1
                yield (new_row, new_col, index, new_steps), grid[new_row][new_col]

    def goal_test(state: State) -> bool:
        row, col, _, steps = state
        return row == height - 1 and col == width - 1 and steps >= min_turn

    solution = dijkstra((0, 0, None, 0), goal_test, successors)
    if solution is None:
        raise ValueError("This should not happen.")
    return solution


def part_1(source: list[list[int]]) -> int:
    solution_node = least_heat_loss(source, 3, 0)

    # Just for fun
    print_solution(solution_node, source)

    return solution_node.cost


def part_2(source: list[list[int]]) -> int | None:
    solution_node = least_heat_loss(source, 10, 4)

    print_solution(solution_node, source)

    return solution_node.cost


# noinspection DuplicatedCode
class UnitTests(unittest.TestCase):

    def test_example_data_part_1(self) -> None:
        self.assertEqual(102, part_1(self.test_source))

    def test_part_1(self) -> None:
        self.assertEqual(686, part_1(self.source))

    def test_example_data_part_2(self) -> None:
        self.assertEqual(94, part_2(self.test_source))

    def test_part_2(self) -> None:
        self.assertEqual(801, part_2(self.source))

    def setUp(self) -> None:
        _()
        folder = os.path.dirname(os.path.realpath(__file__))
        day = f"{str(ints(Path(__file__).name)[0]).zfill(2)}"
        self.source = read_int_matrix(f"{folder}/day_{day}.input")
        self.test_source = read_int_matrix(f"{folder}/test_{day}.input")


if __name__ == '__main__':
    unittest.main()
