#!/usr/bin/env python3
#  -*- coding: utf-8 -*-
__author__ = "Ivo Woltring"
__revised__ = "$revised: 29/12/2021 20:31$"
__copyright__ = "Copyright (c) 2021 Ivo Woltring"
__license__ = "Apache 2.0"
__doc__ = """

"""

from collections import deque
from heapq import heappush, heappop
from typing import Generic, TypeVar, Deque, Hashable, Iterable, Sequence

T = TypeVar('T')


def cyclic_travel_distance(order: Sequence[Hashable], targets: Iterable[Hashable], *,
                           farthest_first: bool = False) -> int:
    """Count forward steps to visit the targets on a repeating cycle.

    Start at the first item of ``order``, which must be nonempty and contain
    distinct items. Each target must be in the cycle. Visiting the current
    item means moving one full lap, not standing still.

    By default, visit targets in the given order. With ``farthest_first=True``,
    always visit the remaining target that takes the most forward steps.
    This uses up repeats first (full laps), then picks the nearest remaining
    item *behind* the current one. The distinct targets are therefore visited
    in backward order from the start. Compared with one full lap per target,
    the total steps saved equal the backward distance to the last such item.
    Neither mode needs to store or rearrange the target sequence.

    >>> cyclic_travel_distance("abcd", "bba")
    8
    >>> cyclic_travel_distance("abcd", "bba", farthest_first=True)
    9
    """
    size = len(order)
    if not size:
        raise ValueError("the cycle must not be empty")
    positions = {item: index for index, item in enumerate(order)}
    if len(positions) != size:
        raise ValueError("items in the cycle must be distinct")

    distance = current = steps_saved = 0
    for target in targets:
        try:
            index = positions[target]
        except KeyError:
            raise ValueError(f"{target!r} is not in the cycle") from None
        if farthest_first:
            distance += size
            steps_saved = max(steps_saved, (-index) % size)
        else:
            distance += (index - current) % size or size
            current = index
    return distance - steps_saved


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._container: list[T] = []

    @property
    def empty(self) -> bool:
        return not self._container  # not is true for empty container

    def push(self, item: T) -> None:
        self._container.append(item)

    def pop(self) -> T:
        return self._container.pop()  # LIFO

    def __repr__(self) -> str:
        return repr(self._container)


class Queue(Generic[T]):
    def __init__(self) -> None:
        self._container: Deque[T] = deque()

    @property
    def empty(self) -> bool:
        return not self._container  # not is true for empty container

    def push(self, item: T) -> None:
        self._container.append(item)

    def pop(self) -> T:
        return self._container.popleft()  # FIFO

    def extend(self, iterable: Iterable[T]):
        self._container.extend(iterable)
        return self

    def __repr__(self) -> str:
        return repr(self._container)


class PriorityQueue(Generic[T]):
    def __init__(self) -> None:
        self._container: list[T] = []

    @property
    def empty(self) -> bool:
        return not self._container  # not is true for empty container

    def push(self, item: T) -> None:
        heappush(self._container, item)  # in by priority

    def pop(self) -> T:
        return heappop(self._container)  # out by priority

    def __repr__(self) -> str:
        return repr(self._container)



def max_k_subsequence(digits: str, k: int) -> str:
    """Return the lexicographically largest subsequence of length k from the string of digits.

    Uses a greedy stack algorithm: for each digit, pop smaller digits from the stack
    while there are enough remaining digits to fill k, then push current digit.
    Finally, take the first k digits from the stack.
    see: 2025 day 3
    """
    n = len(digits)
    if k >= n:
        return digits
    stack: list[str] = []
    to_remove = n - k  # number of digits we can drop
    for i, ch in enumerate(digits):
        # While we can pop and current char is greater than last in stack, pop.
        while stack and to_remove > 0 and stack[-1] < ch:
            stack.pop()
            to_remove -= 1
        stack.append(ch)
    # If still have removals left, drop from the end
    if to_remove:
        stack = stack[:-to_remove]
    # Join and ensure length k
    result = ''.join(stack[:k])
    return result
