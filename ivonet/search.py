# generic_search.py
# From Classic Computer Science Problems in Python Chapter 2
# Copyright 2018 David Kopec
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
from __future__ import annotations

from collections import deque
from heapq import heappush, heappop
from itertools import count
from math import inf
from typing import TypeVar, Iterable, Iterator, Sequence, Generic, List, Callable, Any, Optional, Protocol

from ivonet.collection import PriorityQueue, Stack, Queue

T = TypeVar('T')
C = TypeVar("C", bound="Comparable")

DIRECTIONS = [
    (0, 1),  # right
    (0, -1),  # left
    (1, 0),  # down
    (-1, 0)  # up
]


def linear_contains(iterable: Iterable[T], key: T) -> bool:
    for item in iterable:
        if item == key:
            return True
    return False


class Comparable(Protocol):
    def __eq__(self, other: Any) -> bool:
        ...

    def __lt__(self: C, other: C) -> bool:
        ...

    def __gt__(self: C, other: C) -> bool:
        return (not self < other) and self != other

    def __le__(self: C, other: C) -> bool:
        return self < other or self == other

    def __ge__(self: C, other: C) -> bool:
        return not self < other


def binary_contains(sequence: Sequence[C], key: C) -> bool:
    low: int = 0
    high: int = len(sequence) - 1
    while low <= high:  # while there is still a search space
        mid: int = (low + high) // 2
        if sequence[mid] < key:
            low = mid + 1
        elif sequence[mid] > key:
            high = mid - 1
        else:
            return True
    return False


class Node(Generic[T]):
    def __init__(self, state: T, parent: Optional[Node], cost: float = 0.0, heuristic: float = 0.0) -> None:
        self.state: T = state
        self.parent: Optional[Node] = parent
        self.cost: float = cost
        self.heuristic: float = heuristic

    def __lt__(self, other: Node) -> bool:
        return (self.cost + self.heuristic) < (other.cost + other.heuristic)

    def __repr__(self) -> str:
        if self.parent:
            return f"state[{self.state}] - cost_calculator[{self.cost}] - parent[{self.parent.state}]"
        return f"state[{self.state}] - cost_calculator[{self.cost}] - parent[None]"


def _state_key(state: Any) -> Any:
    """Return a hashable key for a state, converting common unhashable types.

    - lists -> tuples (recursively)
    - tuples -> tuples (with recursive conversion of elements)
    - dicts -> tuple of sorted (key, value_key)
    - sets -> tuple of sorted element keys
    - otherwise: return the state itself if hashable, else repr(state)
    """
    try:
        hash(state)
        return state
    except TypeError:
        # handle common container types
        if isinstance(state, list):
            return tuple(_state_key(x) for x in state)
        if isinstance(state, tuple):
            return tuple(_state_key(x) for x in state)
        if isinstance(state, dict):
            # sort items to produce a deterministic key
            return tuple((k, _state_key(v)) for k, v in sorted(state.items()))
        if isinstance(state, set):
            return tuple(sorted(_state_key(x) for x in state))
        # last resort: use repr (deterministic for immutable contents)
        return repr(state)


def dfs(initial: T, goal_test: Callable[[T], bool], successors: Callable[[T], list[T]]) -> Optional[Node[T]]:
    """Depth first search
    """
    # frontier is where we've yet to go
    frontier: Stack[Node[T]] = Stack()
    frontier.push(Node(initial, None))
    # explored is where we've been (store keys)
    explored: set[Any] = {_state_key(initial)}

    # keep going while there is more to explore
    while not frontier.empty:
        current_node: Node[T] = frontier.pop()
        current_state: T = current_node.state
        # if we found the goal, we're done
        if goal_test(current_state):
            return current_node
        # check where we can go next and haven't explored
        for child in successors(current_state):
            k = _state_key(child)
            if k in explored:  # skip children we already explored
                continue
            explored.add(k)
            frontier.push(Node(child, current_node))
    return None  # went through everything and never found goal


def node_to_path(node: Node[T]) -> List[T]:
    path: List[T] = [node.state]
    # work backwards from end to front
    while node.parent is not None:
        node = node.parent
        path.append(node.state)
    path.reverse()
    return path


def bfs(initial: T, goal_test: Callable[[T], bool], successors: Callable[[T], list[T]]) -> Optional[Node[T]]:
    """Breath first search

    See for a nice implementation with extra's see:
    - Year 2016 day 11
    - Year 2022 day 12
    - Year 2023 day 10
    - year 2024 day 18 - Twist with a new blockage every step
    - year 2025 day 10 - part 1 twist with not being a grid

    Without a goal (distances, flood fill, reachable within n steps) see `bfs_distances`.
    """
    # frontier is where we've yet to go
    frontier: Queue[Node[T]] = Queue()
    frontier.push(Node(initial, None))
    # explored is where we've been (store keys)
    explored: set[Any] = {_state_key(initial)}

    # keep going while there is more to explore
    while not frontier.empty:
        current_node: Node[T] = frontier.pop()
        current_state: T = current_node.state
        # if we found the goal, we're done
        if goal_test(current_state):
            return current_node
        # check where we can go next and haven't explored
        for child in successors(current_state):
            k = _state_key(child)
            if k in explored:  # skip children we already explored
                continue
            explored.add(k)
            frontier.push(Node(child, current_node))
    return None  # went through everything and never found goal


def bfs_shortest(start, end, grid):
    """fastest path from start to end
    :returns: distance, path
    """
    q = deque([(start, 0, [start])])
    seen = {start}
    while q:
        (r, c), dist, path = q.popleft()
        if (r, c) == end:
            return dist, path
        for dr, dc in DIRECTIONS:
            rr, cc = r + dr, c + dc
            if 0 <= rr < len(grid) and 0 <= cc < len(grid[0]) and grid[rr][cc] != "#" and (rr, cc) not in seen:
                seen.add((rr, cc))
                q.append(((rr, cc), dist + 1, path + [(rr, cc)]))
    return None, []


def bfs_shortest_with_distance(start, end, grid):
    """fastest path from start to end
    :returns: distance, [(path, dist)]
    """
    q = deque([(start, 0, [(start, 0)])])
    seen = {start}
    while q:
        (r, c), dist, path = q.popleft()
        if (r, c) == end:
            return dist, path
        for dr, dc in DIRECTIONS:
            rr, cc = r + dr, c + dc
            if 0 <= rr < len(grid) and 0 <= cc < len(grid[0]) and grid[rr][cc] != "#" and (rr, cc) not in seen:
                seen.add((rr, cc))
                q.append(((rr, cc), dist + 1, path + [((rr, cc), dist + 1)]))
    return None, []


def astar(initial: T,
          goal_test: Callable[[T], bool],
          successors: Callable[[T], list[T]],
          heuristic: Callable[[T], float],
          cost: Callable[[T], int]) -> Optional[Node[T]]:
    """The A* (astar)

    The A* (A-star) algorithm is a popular pathfinding and graph traversal algorithm used to find the
    shortest path between a start node and a goal node. It combines the strengths of Dijkstra's algorithm
    and Greedy Best-First-Search by using both the actual cost from the start node and a heuristic
    `estimate of the cost to reach the goal.

    is a dfs but you can provide a cost callback function that can direct your search
    - see 2021/Day15 of the Advent of Code for an implementation example
    - see 2023/Day17 for an implementation with a twist (max steps in a direction and how many steps before turning)

    When the cost depends on the move itself (from -> to) and not only on the next state see `dijkstra`.
    """
    # frontier is where we've yet to go
    frontier: PriorityQueue[Node[T]] = PriorityQueue()
    frontier.push(Node(initial, None, 0.0, heuristic(initial)))
    # explored is where we've been (store keys -> cost)
    explored: dict[Any, float] = {_state_key(initial): 0.0}

    # keep going while there is more to explore
    while not frontier.empty:
        current_node: Node[T] = frontier.pop()
        current_state: T = current_node.state
        # if we found the goal, we're done
        if goal_test(current_state):
            return current_node
        # check where we can go next and haven't explored
        for nb in successors(current_state):
            new_cost: float = current_node.cost + cost(nb)
            k = _state_key(nb)

            if k not in explored or explored[k] > new_cost:
                explored[k] = new_cost
                frontier.push(Node(nb, current_node, new_cost, heuristic(nb)))
    return None  # went through everything and never found goal


def dijkstra(initial: T,
             goal_test: Callable[[T], bool],
             successors: Callable[[T], Iterable[tuple[T, float]]],
             heuristic: Optional[Callable[[T], float]] = None) -> Optional[Node[T]]:
    """Cheapest path search where every step has its own cost (Dijkstra, or A* with a heuristic).

    Unlike `astar`, where the cost only depends on the state you move into, here the
    successors callback yields `(next_state, step_cost)` pairs. That way the cost can depend
    on the transition itself, e.g. turning costs more than moving forward, or the cost of a
    move depends on who moves and how far.

    Args:
        initial: the start state.
        goal_test: returns True when a state is a goal.
        successors: yields `(next_state, step_cost)` pairs; step costs must not be negative.
        heuristic: optional admissible estimate of the remaining cost. When given the search
            becomes A* (A-star); without it, it is plain Dijkstra.

    Returns:
        The goal Node (use `node.cost` for the total cost and `node_to_path(node)` for the path)
        or None if the goal can not be reached.

    Hand-rolled versions of this pattern can be found in:
    - 2015 day 22 (spell casting, cost = mana per spell)
    - 2018 day 22 (switching tools costs 7, moving costs 1)
    - 2021 day 15 (dijkstra variants)
    - 2021 day 23 (cost = distance moved * cost of the amphipod type)
    - 2023 day 17 (state includes direction and steps taken in that direction)
    - 2024 day 16 (turning costs 1000, moving forward costs 1)
    - 2024 day 21 (keypad robots, cost of a move is computed recursively)
    """
    estimate = heuristic or (lambda _: 0)
    frontier: PriorityQueue[Node[T]] = PriorityQueue()
    frontier.push(Node(initial, None, 0, estimate(initial)))
    best: dict[Any, float] = {_state_key(initial): 0}

    while not frontier.empty:
        current_node: Node[T] = frontier.pop()
        if current_node.cost > best[_state_key(current_node.state)]:
            continue  # a cheaper way to this state was already found
        if goal_test(current_node.state):
            return current_node
        for child, step_cost in successors(current_node.state):
            new_cost = current_node.cost + step_cost
            k = _state_key(child)
            if new_cost < best.get(k, inf):
                best[k] = new_cost
                frontier.push(Node(child, current_node, new_cost, estimate(child)))
    return None


def bfs_distances(initial: T,
                  successors: Callable[[T], Iterable[T]],
                  max_depth: Optional[int] = None) -> dict[Any, int]:
    """Breadth First Search (BFS) without a goal: the number of steps to every reachable state.

    Use it as a flood fill (the keys are all the reachable states), to count the states reachable
    within `max_depth` steps, to find the furthest state, or to count how many goals can be reached.

    Args:
        initial: the start state.
        successors: returns the states reachable in one step from a state.
        max_depth: when given, states further than `max_depth` steps away are not explored.

    Returns:
        dict of state -> minimal number of steps from `initial` (`initial` itself has distance 0).
        Unhashable states (e.g. lists) are converted to hashable keys (e.g. tuples).

    Examples of this pattern:
    - 2016 day 13 part 2: `len(bfs_distances(start, successors, max_depth=50))`
    - 2020 day 7 part 1: every bag that can (eventually) contain the shiny gold bag
    - 2023 day 10: `max(bfs_distances(start, successors).values())` is the furthest point of the loop
    - 2023 day 16: every (row, column, direction) state a beam can reach
    - 2023 day 21: plots reachable in exactly n steps are the ones with distance <= n and the same parity as n
    - 2024 day 10 part 1: the number of reachable trail ends (height 9)
    - 2024 day 20: distances from the start and from the end of the race track
    """
    distances: dict[Any, int] = {_state_key(initial): 0}
    frontier: deque[tuple[T, int]] = deque([(initial, 0)])
    while frontier:
        state, distance = frontier.popleft()
        if max_depth is not None and distance >= max_depth:
            continue
        for child in successors(state):
            k = _state_key(child)
            if k in distances:
                continue
            distances[k] = distance + 1
            frontier.append((child, distance + 1))
    return distances


def dijkstra_distances(initial: T,
                       successors: Callable[[T], Iterable[tuple[T, float]]]) -> dict[Any, float]:
    """Dijkstra without a goal: the cheapest cost to every reachable state.

    The weighted brother of `bfs_distances`. The successors callback yields
    `(next_state, step_cost)` pairs, just like for `dijkstra`; step costs must not be negative.

    Returns:
        dict of state -> cheapest total cost from `initial` (`initial` itself costs 0).
        Unhashable states (e.g. lists) are converted to hashable keys (e.g. tuples).

    See also:
    - 2024 day 20 (distances from start and end, combined with cheats)
    """
    best: dict[Any, float] = {_state_key(initial): 0}
    tie_breaker = count()  # prevents comparing states when costs are equal
    frontier: list[tuple[float, int, T]] = [(0, next(tie_breaker), initial)]
    while frontier:
        cost, _, state = heappop(frontier)
        if cost > best[_state_key(state)]:
            continue  # a cheaper way to this state was already found
        for child, step_cost in successors(state):
            new_cost = cost + step_cost
            k = _state_key(child)
            if new_cost < best.get(k, inf):
                best[k] = new_cost
                heappush(frontier, (new_cost, next(tie_breaker), child))
    return best


def all_shortest_paths(initial: T,
                       goal_test: Callable[[T], bool],
                       successors: Callable[[T], Iterable[tuple[T, float]]]
                       ) -> tuple[Optional[float], list[list[T]]]:
    """All the cheapest paths from `initial` to a goal, not just the first one found.

    Dijkstra that remembers every predecessor reaching a state with the same lowest cost.
    All goal states that can be reached for that lowest cost are collected, so the goal may
    be a set of states (e.g. a location reached from any direction). Goal states are not
    expanded any further. For unweighted searches let the successors yield `(state, 1)`.

    Note:
        The number of paths can grow exponentially (e.g. in an open grid), so only use it
        when the number of cheapest paths is reasonable.

    Args:
        initial: the start state.
        goal_test: returns True when a state is a goal.
        successors: yields `(next_state, step_cost)` pairs; step costs must not be negative.

    Returns:
        (lowest cost, list of paths) where every path is a list of states from `initial` to a goal,
        or (None, []) if no goal can be reached.

    See also:
    - 2024 day 16 part 2 (all tiles that are part of any best path)
    - 2024 day 21 (day_21_a.py: all shortest paths between two keys of a keypad)
    """
    initial_key = _state_key(initial)
    best: dict[Any, float] = {initial_key: 0}
    predecessors: dict[Any, list[Any]] = {initial_key: []}
    states: dict[Any, T] = {initial_key: initial}
    goals: list[Any] = []
    goal_cost: Optional[float] = None
    tie_breaker = count()
    frontier: list[tuple[float, int, T]] = [(0, next(tie_breaker), initial)]

    while frontier:
        cost, _, state = heappop(frontier)
        k = _state_key(state)
        if cost > best[k]:
            continue  # a cheaper way to this state was already found
        if goal_cost is not None and cost > goal_cost:
            break  # every remaining path is more expensive than the best one found
        if goal_test(state):
            goal_cost = cost
            goals.append(k)
            continue
        for child, step_cost in successors(state):
            new_cost = cost + step_cost
            child_key = _state_key(child)
            lowest = best.get(child_key, inf)
            if new_cost < lowest:
                best[child_key] = new_cost
                predecessors[child_key] = [k]
                states[child_key] = child
                heappush(frontier, (new_cost, next(tie_breaker), child))
            elif new_cost == lowest:
                predecessors[child_key].append(k)

    paths: list[list[T]] = []
    stack: list[tuple[Any, list[T]]] = [(goal, [states[goal]]) for goal in goals]
    while stack:  # walk back from every goal through all the predecessors
        k, reversed_path = stack.pop()
        if k == initial_key:
            paths.append(reversed_path[::-1])
            continue
        for predecessor in predecessors[k]:
            stack.append((predecessor, reversed_path + [states[predecessor]]))
    return goal_cost, paths


def longest_path(initial: T,
                 goal_test: Callable[[T], bool],
                 successors: Callable[[T], Iterable[tuple[T, float]]]) -> Optional[Node[T]]:
    """The most expensive (longest) path to a goal that never visits the same state twice.

    Depth First Search (DFS) with backtracking over all simple paths, so it is exhaustive
    and only feasible for small graphs or strongly restricted moves. Tip: compress long
    corridors into weighted edges between crossroads first (see 2023 day 23 part 2).
    Goal states end a path and are not expanded any further.
    For unweighted searches let the successors yield `(state, 1)`.

    Args:
        initial: the start state.
        goal_test: returns True when a state is a goal.
        successors: yields `(next_state, step_cost)` pairs.

    Returns:
        The goal Node at the end of the longest path (use `node.cost` for its length and
        `node_to_path(node)` for the path itself) or None if no goal can be reached.

    See also:
    - 2016 day 17 part 2 (longest path through the vault)
    - 2023 day 23 (longest hike, with and without slopes)
    """
    root = Node(initial, None, 0)
    if goal_test(initial):
        return root
    best: Optional[Node[T]] = None
    on_path: set[Any] = {_state_key(initial)}
    stack: list[tuple[Node[T], Iterator[tuple[T, float]]]] = [(root, iter(successors(initial)))]
    while stack:
        node, children = stack[-1]
        for child, step_cost in children:
            k = _state_key(child)
            if k in on_path:
                continue
            child_node = Node(child, node, node.cost + step_cost)
            if goal_test(child):
                if best is None or child_node.cost > best.cost:
                    best = child_node
                continue
            on_path.add(k)
            stack.append((child_node, iter(successors(child))))
            break
        else:  # all children of this node are done, so backtrack
            stack.pop()
            on_path.discard(_state_key(node.state))
    return best


def connected_components(states: Iterable[T],
                         successors: Callable[[T], Iterable[T]]) -> list[set[Any]]:
    """Group states into connected components (regions) using a flood fill.

    Every state not yet in a group starts a new group containing everything reachable from it
    (via `bfs_distances`). The successors should be symmetric (if b is a successor of a, then a is a
    successor of b); otherwise a group is "everything reachable from its first state that is not
    already in an earlier group". The groups never overlap.

    Args:
        states: all the states to group (e.g. every cell of a grid).
        successors: returns the neighbours that belong to the same group as the given state.

    Returns:
        list of groups (sets of states) in the order they were discovered.
        Unhashable states (e.g. lists) are converted to hashable keys (e.g. tuples).

    See also:
    - 2021 day 9 part 2 (basins between the 9's)
    - 2024 day 12 (garden regions and the number of sides of a region)
    - ivonet.graph.Graph.connected_groups for the same on a Graph object
    """
    seen: set[Any] = set()

    def not_seen_successors(state: T) -> Iterable[T]:
        return (child for child in successors(state) if _state_key(child) not in seen)

    groups: list[set[Any]] = []
    for state in states:
        if _state_key(state) in seen:
            continue
        group = set(bfs_distances(state, not_seen_successors))
        seen |= group
        groups.append(group)
    return groups


def all_the_paths_from_start_end(start, end, grid) -> list[list[tuple[int, int]]]:
    """all paths from start to end
    :returns: list of paths
    """
    paths = []
    q = deque([(start, [start])])
    seen = {start}
    while q:
        (r, c), path = q.popleft()
        if (r, c) == end:
            paths.append(path)
            continue
        for dr, dc in DIRECTIONS:
            rr, cc = r + dr, c + dc
            if 0 <= rr < len(grid) and 0 <= cc < len(grid[0]) and grid[rr][cc] != "#" and (rr, cc) not in seen:
                seen.add((rr, cc))
                q.append(((rr, cc), path + [(rr, cc)]))
    return paths


def count_paths_with_mandatory_dag(initial: T,
                                   goal_test: Callable[[T], bool],
                                   successors: Callable[[T], list[T]],
                                   mandatory: frozenset[T] = frozenset(),
                                   memo: dict = None
                                   ) -> int:
    """
    Counts the number of paths from the initial node to a goal node that visit all mandatory nodes,
    using memoization. Assumes the graph is a Directed Acyclic Graph (DAG) with no cycles.

    This function recursively explores paths from the initial node, ensuring all nodes in the mandatory
    set are visited before reaching a goal node. Memoization is used to cache results based on the
    current node and the remaining mandatory nodes to visit, optimizing for DAGs.

    Args:
        initial (T): The starting node.
        goal_test (Callable[[T], bool]): A function that returns True if the node is a goal.
        successors (Callable[[T], list[T]]): A function that returns the list of successor nodes for a given node.
        mandatory (frozenset[T]): A frozenset (hashable so good for memo keys) of nodes that must be visited in the path.
        memo (dict, optional): A dictionary for memoization. If None, a new dict is created.

    Returns:
        int: The number of paths from initial to a goal node that visit all mandatory nodes.

    Note:
        Assumes no cycles in the graph; infinite recursion may occur otherwise.

    See also:
        - unittests for examples
        - y2025/day_11
    """
    if memo is None:
        memo = {}

    if mandatory is None:
        mandatory = frozenset()

    def recurse(current: T, remaining: frozenset[T]) -> int:
        if goal_test(current):
            return 1 if not remaining else 0
        key = (current, remaining)
        if key in memo:
            return memo[key]
        count = 0
        for next_node in successors(current):
            new_remaining = remaining - {next_node} if next_node in remaining else remaining
            count += recurse(next_node, new_remaining)
        memo[key] = count
        return count

    return recurse(initial, mandatory)
