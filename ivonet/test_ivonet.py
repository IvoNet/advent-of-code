#!/usr/bin/env python
#  -*- coding: utf-8 -*-
from unittest import TestCase, main

from ivonet.alphabet import base_26_encode_string, sum_letter_values_of_word, alphabet, product_letter_values_of_word, \
    base_26_decode_string
from ivonet.calc import base_10_to_base_x, base_3
from ivonet.cdll import CircularDoublyLinkedList
from ivonet.collection import cyclic_travel_distance
from ivonet.grid import squares, count_squares, Location
from ivonet.hexa import number_as_word
from ivonet.iter import consecutive_element_pairing
from ivonet.roman_numerals import roman
from ivonet.search import count_paths_with_mandatory_dag, astar, node_to_path, bfs, dfs, dijkstra, bfs_distances, \
    dijkstra_distances, all_shortest_paths, longest_path, connected_components
from ivonet.str import sort_str, is_sorted, letters, OpenCloseTags, TagError

TAG_ERROR = "Should have raised a TagError"


class TestCyclicTravelDistance(TestCase):
    def test_numeric_cycle_with_repeats_and_wraparound(self):
        order = (10, 20, 30, 40, 50)
        targets = [30, 50, 50, 30]
        self.assertEqual(12, cyclic_travel_distance(order, iter(targets)))
        self.assertEqual(17, cyclic_travel_distance(order, iter(targets), farthest_first=True))

    def test_no_targets_and_full_laps(self):
        for greedy in (False, True):
            with self.subTest(farthest_first=greedy):
                self.assertEqual(0, cyclic_travel_distance("abc", "", farthest_first=greedy))
                self.assertEqual(6, cyclic_travel_distance("abc", "aa", farthest_first=greedy))

    def test_invalid_cycle_or_target(self):
        for order, targets in [("", ""), ("aba", "a"), ("ab", "c")]:
            with self.subTest(order=order, targets=targets), self.assertRaises(ValueError):
                cyclic_travel_distance(order, targets)


class TestBase(TestCase):
    def test_base_10_to_x(self):
        self.assertTrue(base_10_to_base_x("102", 3) == "11")

    def test_base_3(self):
        self.assertEqual(base_3(102), "11")


class TestRomanConversion(TestCase):
    def setUp(self):
        self.numbers = [(1, 'I'), (3, 'III'), (4, 'IV'), (27, 'XXVII'), (44, 'XLIV'),
                        (93, 'XCIII'), (141, 'CXLI'), (402, 'CDII'), (575, 'DLXXV'),
                        (1024, 'MXXIV'), (3000, 'MMM')]

    def test_to_roman(self):
        for num in self.numbers:
            self.assertEqual(num[0], roman(num[1]))

    def test_to_arabic(self):
        for num in self.numbers:
            self.assertEqual(num[1], roman(num[0]))


class TestHexadecimal(TestCase):
    def test_number_as_word(self):
        self.assertEqual("SOCIAAL", number_as_word(84679335))
        self.assertEqual("BELEID", number_as_word(12484125))
        self.assertEqual("ALS", number_as_word(2677))
        self.assertEqual("BASISFILOSOFIE", number_as_word(52443814518132510))
        self.assertEqual("IS", number_as_word(21))
        self.assertEqual("GOEDBEDOELDE", number_as_word(159350783010782))
        self.assertEqual("IDEOLOGIE", number_as_word(8019970334))
        self.assertEqual("DE", number_as_word(222))
        self.assertEqual("BIOLOGE", number_as_word(185626782))
        self.assertEqual("ZAG", number_as_word(681))
        self.assertEqual("ZES", number_as_word(741))
        self.assertEqual("DEZELFDE", number_as_word(3727589342))
        self.assertEqual("BOLACCACIAS", number_as_word(12127591645605))


class UnitTests(TestCase):
    def test_consecutive_element_paring(self):
        self.assertEqual(consecutive_element_pairing([1, 2, 3, 4, 5, 6], elements=7, map_to_func=list), [])
        self.assertEqual(consecutive_element_pairing([1, 2, 3, 4, 5, 6], elements=3, map_to_func=list),
                         [[1, 2, 3], [2, 3, 4], [3, 4, 5], [4, 5, 6]])
        # first pair to the list ^^^ then sum the the separate sub lists and make that into a list
        self.assertEqual(consecutive_element_pairing([1, 2, 3, 4, 5, 6], elements=3, map_to_func=sum),
                         [6, 9, 12, 15])
        self.assertEqual(
            consecutive_element_pairing([1, 2, 3, 4, 5, 6], elements=3,
                                        map_to_func=lambda z: "".join([str(x) for x in z])),
            ['123', '234', '345', '456'])


class TestAlphabet(TestCase):
    def test_base_26_encoded(self):
        self.assertEqual(0, base_26_encode_string("A"))
        self.assertEqual(1, base_26_encode_string("B"))
        self.assertEqual(25, base_26_encode_string("z"))
        self.assertEqual(26, base_26_encode_string("ba"))
        self.assertEqual(16197, base_26_encode_string("XYZ"))
        self.assertEqual(3296799508237, base_26_encode_string("PUMEGENMB"))
        self.assertEqual(9849791328331451697274678861440325, base_26_encode_string(alphabet()))
        self.assertEqual(
            20569858802338608448364049446852061780140090404415032130205785332253615286792604334631099850853638206681253072973938092469074262459481025482721597642516904700401181296799991465053389302729514,
            base_26_encode_string(
                "FCJNIPMLEEUHUATKMSOZUTXLEZBBFTLKYHXLLORKXQDDIFJCDCZGJWANKVALRMVNZSDRRHDXEICQVBSLUKKLYVEWGGFOKUHEBPHIHLIJPXTQEOANYBDOIWPLKRLVNXTKVGBCDSK"))

    def test_base_26_decoded(self):
        self.assertEqual("A", base_26_decode_string(0))
        self.assertEqual("PUMEGENMB", base_26_decode_string(3296799508237))
        self.assertEqual(9849791328331451697274678861440325, base_26_encode_string(alphabet()))
        self.assertEqual(
            "FCJNIPMLEEUHUATKMSOZUTXLEZBBFTLKYHXLLORKXQDDIFJCDCZGJWANKVALRMVNZSDRRHDXEICQVBSLUKKLYVEWGGFOKUHEBPHIHLIJPXTQEOANYBDOIWPLKRLVNXTKVGBCDSK",
            base_26_decode_string(
                20569858802338608448364049446852061780140090404415032130205785332253615286792604334631099850853638206681253072973938092469074262459481025482721597642516904700401181296799991465053389302729514
            ))

    def test_sum_letter_values_of_word(self):
        self.assertEqual(3, sum_letter_values_of_word("aaa"))
        self.assertEqual(27, sum_letter_values_of_word("az"))
        self.assertEqual(25, sum_letter_values_of_word("az", 0))
        self.assertEqual(351, sum_letter_values_of_word(alphabet()))

    def test_product_letter_values_of_word(self):
        self.assertEqual(403291461126605635584000000, product_letter_values_of_word(alphabet()))


class StringFunctions(TestCase):
    def test_sort_alphanumerical(self):
        self.assertEqual("abdij", sort_str("abdij"))
        self.assertEqual("jidba", sort_str("abdij", True))

    def test_is_sorted(self):
        self.assertFalse(is_sorted("za"))
        self.assertTrue(is_sorted("za", True))
        self.assertTrue(is_sorted("aabbccdd"))

    def test_letters(self):
        self.assertEqual("HW", letters("Hallo Wereld"))
        self.assertEqual("ae", letters("Hallo Wereld", 1))

    def test_open_close_tags(self):
        oc = OpenCloseTags("<<<((({{{[[[]]]}}})))>>>")
        self.assertTrue(oc.is_valid())
        self.assertEqual({'actual': None,
                          'expected': None,
                          'incomplete': '',
                          'source': '<<<((({{{[[[]]]}}})))>>>',
                          'valid': True}, oc.meta())
        oc = OpenCloseTags("<]")
        self.assertFalse(oc.is_valid())
        self.assertEqual({'actual': ']',
                          'expected': '>',
                          'incomplete': '',
                          'source': '<]',
                          'valid': False}, oc.meta())
        oc = OpenCloseTags("<>>")
        self.assertFalse(oc.is_valid())
        oc = OpenCloseTags("""=/;:?+""", tags="/?;:=+")
        self.assertTrue(oc.is_valid())

    def test_open_closet_tags_exception(self):
        try:
            OpenCloseTags("<>>", exception=True)
            self.fail(TAG_ERROR)
        except TagError as e:
            self.assertEqual("Expected to be finished, but found > instead.", str(e))
            self.assertEqual(">", e.actual)

        try:
            OpenCloseTags("<]", exception=True)
            self.fail(TAG_ERROR)
        except TagError as e:
            self.assertEqual(">", e.expected)
            self.assertEqual("]", e.actual)
            self.assertEqual("Expected >, but found ] instead.", str(e))

        try:
            OpenCloseTags("<[{()()", exception=True)
            self.fail(TAG_ERROR)
        except TagError as e:
            self.assertEqual("}]>", e.incomplete)
            self.assertEqual("Expected these closing tags '}]>'.", str(e))


class CircularDoublyLinkedListTests(TestCase):

    def setUp(self) -> None:
        self.cdll = CircularDoublyLinkedList()

    def test_cdll_1(self):
        self.cdll.extend(range(100))
        self.cdll.append("A")
        self.cdll.previous()
        self.assertEqual("A", self.cdll.get())
        self.assertEqual(101, len(self.cdll))

    def test_cdll_remove(self):
        self.cdll.append(1)
        self.assertEqual(1, len(self.cdll))
        self.cdll.remove_index(0)
        self.assertEqual(0, len(self.cdll))
        self.cdll.remove_index(0)
        self.assertEqual(0, len(self.cdll))

    def test_cdll_subscriptable(self):
        self.cdll.append(1)
        self.cdll.append(2)
        self.assertEqual(1, self.cdll[0])
        self.assertEqual(1, self.cdll[2])
        self.assertEqual(1, self.cdll[4])
        self.assertEqual(2, self.cdll[1])
        self.assertEqual(2, self.cdll[3])

    def test_next(self):
        self.cdll.extend(range(200))
        [self.cdll.next() for _ in range(50)]
        self.assertEqual(50, self.cdll.get())

    def test_previous(self):
        self.cdll.extend(range(200))
        [self.cdll.previous() for _ in range(50)]
        self.assertEqual(150, self.cdll.get())

    def test_remove(self):
        self.cdll.extend(range(2))
        self.cdll.remove(self.cdll.node(0))
        self.cdll.remove(self.cdll.node(0))
        self.cdll.remove(self.cdll.node(0))
        self.assertEqual(None, self.cdll.get())

    def test_remove_current(self):
        self.cdll.extend(range(5))
        current = self.cdll.next()
        self.cdll.remove(current)
        self.assertEqual(2, self.cdll.get())

    def test_popleft(self):
        self.cdll.extend(range(5))
        self.cdll.node(4)
        self.assertEqual(0, self.cdll.popleft())
        self.assertEqual(1, self.cdll.popleft())
        self.assertEqual(2, self.cdll[0])
        self.assertEqual(3, len(self.cdll))
        self.cdll.previous()
        self.assertEqual(3, self.cdll.get())


class TestSearch(TestCase):
    def test_count_paths_no_mandatory(self):
        graph = {'A': ['B'], 'B': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        mandatory = frozenset()
        result = count_paths_with_mandatory_dag(initial, goal_test, successors, mandatory)
        self.assertEqual(1, result)

    def test_count_paths_with_mandatory(self):
        graph = {'A': ['B', 'D'], 'B': ['C'], 'D': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        mandatory = frozenset(['B'])
        result = count_paths_with_mandatory_dag(initial, goal_test, successors, mandatory)
        self.assertEqual(1, result)

    def test_count_paths_multiple_mandatory_no_path(self):
        graph = {'A': ['B', 'D'], 'B': ['C'], 'D': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        mandatory = frozenset(['B', 'D'])
        result = count_paths_with_mandatory_dag(initial, goal_test, successors, mandatory)
        self.assertEqual(0, result)

    def test_count_paths_mandatory_on_path(self):
        graph = {'A': ['B'], 'B': ['C'], 'C': ['D'], 'D': []}
        initial = 'A'
        goal_test = lambda x: x == 'D'
        successors = lambda x: graph[x]
        mandatory = frozenset(['B', 'C'])
        result = count_paths_with_mandatory_dag(initial, goal_test, successors, mandatory)
        self.assertEqual(1, result)

    def test_count_paths_no_path_due_to_mandatory(self):
        graph = {'A': ['B'], 'B': []}
        initial = 'A'
        goal_test = lambda x: x == 'B'
        successors = lambda x: graph[x]
        mandatory = frozenset(['C'])
        result = count_paths_with_mandatory_dag(initial, goal_test, successors, mandatory)
        self.assertEqual(0, result)

    def test_count_paths_multiple_paths_no_mandatory(self):
        graph = {'A': ['B', 'C'], 'B': ['D'], 'C': ['D'], 'D': []}
        initial = 'A'
        goal_test = lambda x: x == 'D'
        successors = lambda x: graph[x]
        mandatory = frozenset()
        result = count_paths_with_mandatory_dag(initial, goal_test, successors, mandatory)
        self.assertEqual(2, result)

    def test_astar_simple_path(self):
        graph = {'A': ['B'], 'B': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        heuristic = {'A': 2, 'B': 1, 'C': 0}
        cost = lambda x: 1
        node = astar(initial, goal_test, successors, lambda x: heuristic[x], cost)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(['A', 'B', 'C'], path)
        self.assertEqual(2, node.cost)

    def test_astar_multiple_paths(self):
        graph = {'A': ['B', 'D'], 'B': ['C'], 'D': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        heuristic = {'A': 3, 'B': 1, 'D': 2, 'C': 0}
        cost = lambda x: 1 if x != 'D' else 2  # higher cost for D
        node = astar(initial, goal_test, successors, lambda x: heuristic[x], cost)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(['A', 'B', 'C'], path)  # should choose the cheaper path
        self.assertEqual(2, node.cost)

    def test_astar_no_path(self):
        graph = {'A': ['B'], 'B': [], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        heuristic = {'A': 1, 'B': 0, 'C': 0}
        cost = lambda x: 1
        node = astar(initial, goal_test, successors, lambda x: heuristic[x], cost)
        self.assertIsNone(node)

    def test_astar_start_is_goal(self):
        graph = {'A': ['B'], 'B': []}
        initial = 'A'
        goal_test = lambda x: x == 'A'
        successors = lambda x: graph[x]
        heuristic = {'A': 0, 'B': 1}
        cost = lambda x: 1
        node = astar(initial, goal_test, successors, lambda x: heuristic[x], cost)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(['A'], path)
        self.assertEqual(0, node.cost)

    def test_bfs_simple_path(self):
        graph = {'A': ['B'], 'B': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        node = bfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(['A', 'B', 'C'], path)
        self.assertEqual(0, node.cost)  # BFS doesn't set cost

    def test_bfs_multiple_paths(self):
        graph = {'A': ['B', 'D'], 'B': ['C'], 'D': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        node = bfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        # BFS may find either path, but both have same length
        self.assertIn(path, [['A', 'B', 'C'], ['A', 'D', 'C']])
        self.assertEqual(0, node.cost)

    def test_bfs_no_path(self):
        graph = {'A': ['B'], 'B': [], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        node = bfs(initial, goal_test, successors)
        self.assertIsNone(node)

    def test_bfs_start_is_goal(self):
        graph = {'A': ['B'], 'B': []}
        initial = 'A'
        goal_test = lambda x: x == 'A'
        successors = lambda x: graph[x]
        node = bfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(['A'], path)
        self.assertEqual(0, node.cost)

    def test_dfs_simple_path(self):
        graph = {'A': ['B'], 'B': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(['A', 'B', 'C'], path)
        self.assertEqual(0, node.cost)  # DFS doesn't set cost

    def test_dfs_multiple_paths(self):
        graph = {'A': ['B', 'D'], 'B': ['C'], 'D': ['C'], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        # DFS explores deep, so finds A-D-C first
        self.assertEqual(['A', 'D', 'C'], path)
        self.assertEqual(0, node.cost)

    def test_dfs_no_path(self):
        graph = {'A': ['B'], 'B': [], 'C': []}
        initial = 'A'
        goal_test = lambda x: x == 'C'
        successors = lambda x: graph[x]
        node = dfs(initial, goal_test, successors)
        self.assertIsNone(node)

    def test_dfs_start_is_goal(self):
        graph = {'A': ['B'], 'B': []}
        initial = 'A'
        goal_test = lambda x: x == 'A'
        successors = lambda x: graph[x]
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(['A'], path)
        self.assertEqual(0, node.cost)

    def test_dfs_with_list_states(self):
        # Test DFS with unhashable states (lists) to cover _state_key usage
        initial = [0, 0]
        goal_test = lambda x: x == [2, 2]
        def successors(state):
            x, y = state
            succ = []
            if x < 2:
                succ.append([x + 1, y])
            if y < 2:
                succ.append([x, y + 1])
            return succ
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        # DFS may find different paths, but should reach [2,2]
        self.assertEqual(path[-1], [2, 2])
        self.assertEqual(0, node.cost)

    def test_dfs_with_dict_states(self):
        # Test DFS with dict states to cover _state_key for dicts
        initial = {'x': 0, 'y': 0}
        goal_test = lambda s: s['x'] == 2 and s['y'] == 2
        def successors(state):
            x, y = state['x'], state['y']
            succ = []
            if x < 2:
                succ.append({'x': x + 1, 'y': y})
            if y < 2:
                succ.append({'x': x, 'y': y + 1})
            return succ
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(path[-1], {'x': 2, 'y': 2})
        self.assertEqual(0, node.cost)

    def test_dfs_with_nested_states(self):
        # Test DFS with nested unhashable states to cover recursive _state_key
        initial = {'pos': [0, 0], 'visited': set()}
        goal_test = lambda s: s['pos'] == [2, 2]
        def successors(state):
            x, y = state['pos']
            visited = state['visited']
            succ = []
            if x < 2 and (x+1, y) not in visited:
                new_visited = visited | {(x+1, y)}
                succ.append({'pos': [x+1, y], 'visited': new_visited})
            if y < 2 and (x, y+1) not in visited:
                new_visited = visited | {(x, y+1)}
                succ.append({'pos': [x, y+1], 'visited': new_visited})
            return succ
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(path[-1]['pos'], [2, 2])
        self.assertEqual(0, node.cost)

    def test_dfs_with_tuple_states(self):
        # Test DFS with tuple states containing unhashable elements to cover _state_key for tuples
        initial = (0, {'y': 0})
        goal_test = lambda s: s[0] == 2 and s[1]['y'] == 2
        def successors(state):
            x, d = state
            succ = []
            if x < 2:
                succ.append((x + 1, d))
            if d['y'] < 2:
                new_d = d.copy()
                new_d['y'] += 1
                succ.append((x, new_d))
            return succ
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(path[-1], (2, {'y': 2}))
        self.assertEqual(0, node.cost)

    def test_dfs_with_custom_unhashable_states(self):
        # Test DFS with custom unhashable states to cover _state_key fallback to repr
        class UnhashableClass:
            def __init__(self, value):
                self.value = value
            def __repr__(self):
                return f"UnhashableClass({self.value})"
            def __hash__(self):
                raise TypeError("unhashable")
            def __eq__(self, other):
                return isinstance(other, UnhashableClass) and self.value == other.value

        initial = UnhashableClass(0)
        goal_test = lambda x: x.value == 2
        successors = lambda x: [UnhashableClass(x.value + 1)] if x.value < 2 else []
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(path[-1].value, 2)
        self.assertEqual(0, node.cost)

    def test_dfs_with_cycles(self):
        # Test DFS with cycles to cover the explored check (line 135)
        graph = {0: [1], 1: [2, 0], 2: []}
        initial = 0
        goal_test = lambda x: x == 2
        successors = lambda x: graph[x]
        node = dfs(initial, goal_test, successors)
        self.assertIsNotNone(node)
        path = node_to_path(node)
        self.assertEqual(path, [0, 1, 2])
        self.assertEqual(0, node.cost)

    def test_dijkstra_cost_depends_on_the_move(self):
        graph = {'A': [('B', 1), ('C', 5)], 'B': [('C', 1)], 'C': []}
        node = dijkstra('A', lambda x: x == 'C', lambda x: graph[x])
        self.assertEqual(['A', 'B', 'C'], node_to_path(node))
        self.assertEqual(2, node.cost)

    def test_dijkstra_with_heuristic_on_grid(self):
        grid = ["...",
                ".#.",
                "..."]
        goal = (2, 2)

        def successors(state):
            r, c = state
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < 3 and 0 <= nc < 3 and grid[nr][nc] != "#":
                    yield (nr, nc), 2 if nr != r else 1  # vertical moves are more expensive

        node = dijkstra((0, 0), lambda x: x == goal, successors,
                        heuristic=lambda x: abs(goal[0] - x[0]) + abs(goal[1] - x[1]))
        self.assertEqual(6, node.cost)
        self.assertIsNone(dijkstra((0, 0), lambda x: x == (1, 1), successors))

    def test_bfs_distances_with_max_depth(self):
        graph = {'A': ['B', 'C'], 'B': ['D'], 'C': ['D'], 'D': ['E'], 'E': [], 'F': ['A']}
        self.assertEqual({'A': 0, 'B': 1, 'C': 1, 'D': 2, 'E': 3}, bfs_distances('A', lambda x: graph[x]))
        self.assertEqual({'A': 0, 'B': 1, 'C': 1}, bfs_distances('A', lambda x: graph[x], max_depth=1))

    def test_dijkstra_distances(self):
        graph = {'A': [('B', 1), ('C', 4)], 'B': [('C', 1)], 'C': [('A', 1)], 'D': [('A', 1)]}
        self.assertEqual({'A': 0, 'B': 1, 'C': 2}, dijkstra_distances('A', lambda x: graph[x]))

    def test_all_shortest_paths(self):
        graph = {'S': [('A', 1), ('B', 1), ('G', 3)], 'A': [('G', 1)], 'B': [('G', 1), ('H', 1)],
                 'G': [], 'H': [('X', 5)], 'X': []}
        cost, paths = all_shortest_paths('S', lambda x: x in 'GX', lambda x: graph[x])
        self.assertEqual(2, cost)
        self.assertCountEqual([['S', 'A', 'G'], ['S', 'B', 'G']], paths)
        self.assertEqual((None, []), all_shortest_paths('S', lambda x: x == 'Z', lambda x: graph[x]))

    def test_all_shortest_paths_with_multiple_goal_states(self):
        # goal is a location reached from any direction (state = (location, direction))
        graph = {('s', 'E'): [(('g', 'E'), 1), (('s', 'N'), 1000)],
                 ('s', 'N'): [(('g', 'N'), 1)],
                 ('g', 'E'): [], ('g', 'N'): []}
        cost, paths = all_shortest_paths(('s', 'E'), lambda x: x[0] == 'g', lambda x: graph[x])
        self.assertEqual(1, cost)
        self.assertEqual([[('s', 'E'), ('g', 'E')]], paths)

    def test_longest_path_never_revisits_a_state(self):
        graph = {'A': [('B', 1), ('C', 1)], 'B': [('C', 1), ('D', 1)], 'C': [('B', 1), ('D', 5)], 'D': []}
        node = longest_path('A', lambda x: x == 'D', lambda x: graph[x])
        self.assertEqual(['A', 'B', 'C', 'D'], node_to_path(node))
        self.assertEqual(7, node.cost)
        self.assertIsNone(longest_path('A', lambda x: x == 'E', lambda x: graph[x]))

    def test_connected_components(self):
        grid = ["AAB",
                "ABB",
                "CCB"]

        def same_plant(state):
            r, c = state
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < 3 and 0 <= nc < 3 and grid[nr][nc] == grid[r][c]:
                    yield nr, nc

        groups = connected_components(((r, c) for r in range(3) for c in range(3)), same_plant)
        self.assertEqual([{(0, 0), (0, 1), (1, 0)},
                          {(0, 2), (1, 1), (1, 2), (2, 2)},
                          {(2, 0), (2, 1)}], groups)

    def test_connected_components_do_not_overlap_with_directed_successors(self):
        graph = {1: [], 2: [1], 3: []}
        self.assertEqual([{1}, {2}, {3}], connected_components([1, 2, 3], lambda x: graph[x]))


class TestGridSquares(TestCase):
    def test_axis_aligned_squares(self):
        grid = ["#.#.#",
                ".....",
                "#.#.#",
                ".....",
                "#.#.#"]
        found = squares(grid)
        self.assertEqual(5, len(found))
        self.assertIn(frozenset({Location(0, 0), Location(0, 4), Location(4, 0), Location(4, 4)}), found)

    def test_rotated_square_only_found_when_rotated(self):
        grid = ["..#..",
                ".....",
                "#...#",
                ".....",
                "..#.."]
        self.assertEqual(0, count_squares(grid))
        self.assertEqual({frozenset({Location(0, 2), Location(2, 4), Location(4, 2), Location(2, 0)})},
                         squares(grid, rotated=True))

    def test_rotated_includes_axis_aligned(self):
        grid = ["#" * 7] * 7
        self.assertEqual(91, count_squares(grid))
        self.assertEqual(196, count_squares(grid, rotated=True))

    def test_custom_value_in_list_grid(self):
        grid = [[1, 1, 0],
                [1, 1, 0]]
        self.assertEqual(1, count_squares(grid, value=1))
        self.assertEqual(0, count_squares(grid, value=0))


if __name__ == "__main__":
    main()
