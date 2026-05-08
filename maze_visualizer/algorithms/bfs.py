"""Breadth-First Search — guaranteed shortest path on unweighted graphs."""
from __future__ import annotations

from collections import deque
from typing import Deque, Set, Tuple

from algorithms.base import BaseAlgorithm

Pos = Tuple[int, int]


class BFS(BaseAlgorithm):
    """
    FIFO queue expansion.

    Every node is expanded in the order it was discovered, so the first time
    the goal is reached it is guaranteed to be via the shortest path (in terms
    of number of steps).
    """

    name = "Breadth-First Search"

    # ── Setup ─────────────────────────────────────────────────────────────────

    def _setup(self) -> None:
        self._queue: Deque[Pos] = deque([self.start])

    def _frontier_snapshot(self) -> Set[Pos]:
        return set(self._queue)

    # ── Step ──────────────────────────────────────────────────────────────────

    def step(self) -> None:
        if self.state.done:
            return

        if not self._queue:
            self._finish(found=False)
            return

        current = self._queue.popleft()
        self.state.current = current

        if current == self.goal:
            self._finish(found=True)
            return

        self.state.visited.add(current)
        self.state.nodes_explored += 1

        for nb in self.grid.neighbors(current):
            if nb not in self._came_from:
                self._came_from[nb] = current
                self._queue.append(nb)

        self._update_frontier()
        self._tick()
