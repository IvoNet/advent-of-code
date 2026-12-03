#!/usr/bin/env python3
#  -*- coding: utf-8 -*-
from __future__ import annotations

__author__ = "Ivo Woltring"
__copyright__ = "Copyright (c) 2022 Ivo Woltring"
__license__ = "Apache 2.0"
__doc__ = """
If a part of the code is not part of the post it is probably 
code I found reusable and I may have moved it to my 'ivonet' library.
you can find that here: https://github.com/IvoNet/advent-of-code/tree/master/ivonet
"""

import os
import sys
import unittest
from pathlib import Path

from ivonet.files import read_rows
from ivonet.iter import ints
from ivonet.search import bfs_distances

sys.dont_write_bytecode = True

DEBUG = True


# noinspection DuplicatedCode
def _(*args, end="\n", sep=" "):
    if DEBUG:
        print(sep.join(str(x) for x in args), end=end)


class Obsidian:
    """Obsidian has an outside surface, but it might also trap air inside.
    A cube has 6 sides, but if it is surrounded by cubes it has 0 outside surface.
    as it is one big obsidian cube some side(s) should always connect and those are the inside surface.
    keeping track of outside and inside surface areas is a good idea.
    """

    def __init__(self, source) -> None:
        self.cubes = self.parse(source)

    @staticmethod
    def parse(source) -> set[tuple[int, int, int]]:
        coordinates = set()
        for line in source:
            x, y, z = ints(line)
            coordinates.add((x, y, z))
        return coordinates

    @staticmethod
    def sides(x, y, z):
        return {
            (x + 1, y, z),
            (x - 1, y, z),
            (x, y + 1, z),
            (x, y - 1, z),
            (x, y, z + 1),
            (x, y, z - 1)
        }

    def outside_air(self) -> set[tuple[int, int, int]]:
        """this one is for part 2 of the puzzle.
        - it is a flood fill (Breadth First Search (BFS)) of the air around the obsidian.
        - the flood fill stays within a bounding box one larger than the obsidian on every side,
          so the box is surrounded by a shell of air, and it starts in a corner of that shell.
        - all the air it reaches is outside air; air trapped inside the obsidian can never be reached.
        - my first solution did a flood fill per side with a size threshold (1500) as a hack to decide
          if it escaped to the outside. This single flood fill needs no threshold.
        """
        low = [min(cube[axis] for cube in self.cubes) - 1 for axis in range(3)]
        high = [max(cube[axis] for cube in self.cubes) + 1 for axis in range(3)]

        def air_around(cube):
            return [side for side in self.sides(*cube)
                    if side not in self.cubes and all(low[axis] <= side[axis] <= high[axis] for axis in range(3))]

        return set(bfs_distances(tuple(low), air_around))

    def outside_surface_area(self):
        """gives the answer to part 1 of the puzzle:
        just iterate over all cubes get all its sides (6) and check if they are already in the cube list.
        """
        surface_area = 0
        for cube in self.cubes:
            for side in self.sides(*cube):
                if side not in self.cubes:
                    surface_area += 1
        return surface_area

    def calc_outside_surface_area(self):
        outside = self.outside_air()
        surface_area = 0
        for cube in self.cubes:
            for side in self.sides(*cube):
                if side in outside:
                    surface_area += 1
        return surface_area


def part_1(source):
    return Obsidian(source).outside_surface_area()


def part_2(source):
    return Obsidian(source).calc_outside_surface_area()


class UnitTests(unittest.TestCase):

    def setUp(self) -> None:
        if DEBUG:
            print()
        day = str(ints(Path(__file__).name)[0])
        self.source = read_rows(f"{os.path.dirname(__file__)}/day_{day.zfill(2)}.input")
        self.test_source = read_rows("""2,2,2
1,2,2
3,2,2
2,1,2
2,3,2
2,2,1
2,2,3
2,2,4
2,2,6
1,2,5
3,2,5
2,1,5
2,3,5""")

    def test_example_data_part_1(self):
        self.assertEqual(64, part_1(self.test_source))

    def test_part_1(self):
        self.assertEqual(3374, part_1(self.source))

    def test_example_data_part_2(self):
        self.assertEqual(58, part_2(self.test_source))

    def test_part_2(self):
        self.assertEqual(2010, part_2(self.source))


if __name__ == '__main__':
    unittest.main()
