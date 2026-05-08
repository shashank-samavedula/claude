"""Greedy Best-First Search — heuristic-only priority; NOT guaranteed optimal."""
from __future__ import annotations

import heapq
from typing import List, Set, Tuple

from algorithms.base import BaseAlgorithm
from utils.helpers import manhattan

Pos = Tuple[int, int]


class Greedy(BaseAlgorithm):
    """
    Expands nodes ordered solely by the Manhattan distance to the goal.

    Ignores the cost already paid (g-score), so it rushes toward the goal
    greedily.  Very fast in open spaces but can be led astray by dead ends,
    and the resulting path is generally *not* the shortest.
    """

    name = "Greedy Best-First"

    # ── Setup ─────────────────────────────────────────────────────────────────

    def _setup(self) -> None:
        h = manhattan(self.start, self.goal)
        # Heap entries: (h_score, pos)
        self._heap: List[Tuple[float, Pos]] = [(h, self.start)]

    def _frontier_snapshot(self) -> Set[Pos]:
        return {entry[1] for entry in self._heap} - self.state.visited

    # ── Step ──────────────────────────────────────────────────────────────────

    def step(self) -> None:
        if self.state.done:
            return

        # Drain stale entries.
        while self._heap and self._heap[0][1] in self.state.visited:
            heapq.heappop(self._heap)

        if not self._heap:
            self._finish(found=False)
            return

        _h, current = heapq.heappop(self._heap)
        self.state.current = current
        self.state.visited.add(current)
        self.state.nodes_explored += 1

        if current == self.goal:
            self._finish(found=True)
            return

        for nb in self.grid.neighbors(current):
            if nb not in self.state.visited and nb not in self._came_from:
                self._came_from[nb] = current
                h = manhattan(nb, self.goal)
                heapq.heappush(self._heap, (h, nb))

        self._update_frontier()
        self._tick()
