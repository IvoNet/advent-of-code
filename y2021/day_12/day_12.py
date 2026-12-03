#!/usr/bin/env python3
#  -*- coding: utf-8 -*-
__author__ = "Ivo Woltring"
__copyright__ = "Copyright (c) 2021 Ivo Woltring"
__license__ = "Apache 2.0"

import sys
import unittest
from collections import defaultdict
from pathlib import Path

from ivonet.files import read_rows
from ivonet.iter import ints
from ivonet.search import count_paths_with_mandatory_dag

sys.dont_write_bytecode = True


def prepare(source):
    graph = Graph()
    for x in source:
        graph.add(x)
    return graph


class Graph:

    def __init__(self) -> None:
        self.nodes = defaultdict(list)

    def add(self, s: str):
        a, b = s.split("-")
        self.nodes[a].append(b)
        self.nodes[b].append(a)

    def successors(self, state):
        """Generate the next states of a state: (cave, small caves visited, small cave already visited twice).

        - start can never be visited again
        - a small cave already visited can only be visited again if no small cave has been visited twice yet
        - big caves can always be visited
        """
        cave, visited, twice = state
        for node in self.nodes[cave]:
            if node == "start":
                continue
            if not node.islower():
                yield node, visited, twice
            elif node not in visited:
                yield node, visited | {node}, twice
            elif not twice:
                yield node, visited, True

    def count_paths(self, small_cave_twice=False) -> int:
        """Count all the paths from start to end.

        Every move into a small cave grows the visited set or uses up the "twice" option and two big caves are
        never connected (otherwise there would be infinitely many paths), so the states form a
        Directed Acyclic Graph (DAG) and the paths can be counted with memoization instead of being enumerated.
        In part 1 the option to visit a small cave twice is used up from the start.
        """
        initial = ("start", frozenset(["start"]), not small_cave_twice)
        return count_paths_with_mandatory_dag(initial, lambda state: state[0] == "end", self.successors)


def part_1(source):
    graph = prepare(source)
    return graph.count_paths()


def part_2(source):
    graph = prepare(source)
    return graph.count_paths(small_cave_twice=True)


class UnitTests(unittest.TestCase):

    def setUp(self) -> None:
        day = str(ints(Path(__file__).name)[0])
        self.source = read_rows(str(Path(__file__).parent.joinpath(f"day_{day.zfill(2)}.input")))
        self.test_source_smallest = read_rows("""start-A
start-b
A-c
A-b
b-d
A-end
b-end""")
        self.test_source_bigger = read_rows("""dc-end
HN-start
start-kj
dc-start
dc-HN
LN-dc
HN-end
kj-sa
kj-HN
kj-dc""")
        self.test_source = read_rows("""fs-end
he-DX
fs-he
start-DX
pj-DX
end-zg
zg-sl
zg-pj
pj-he
RW-he
fs-DX
pj-RW
zg-RW
start-pj
he-WI
zg-he
pj-fs
start-RW""")

    def test_example_data_part_1_smallest(self):
        self.assertEqual(10, part_1(self.test_source_smallest))

    def test_example_data_part_1_biggerl(self):
        self.assertEqual(19, part_1(self.test_source_bigger))

    def test_example_data_part_1(self):
        self.assertEqual(226, part_1(self.test_source))

    def test_part_1(self):
        self.assertEqual(3410, part_1(self.source))

    def test_example_data_part_2_smallest(self):
        self.assertEqual(36, part_2(self.test_source_smallest))

    def test_example_data_part_2_bigger(self):
        self.assertEqual(103, part_2(self.test_source_bigger))

    def test_example_data_part_2(self):
        self.assertEqual(3509, part_2(self.test_source))

    def test_part_2(self):
        self.assertEqual(98796, part_2(self.source))


if __name__ == '__main__':
    unittest.main()
