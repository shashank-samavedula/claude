"""Dijkstra's Algorithm — optimal weighted-graph shortest path."""
from __future__ import annotations

import heapq
from typing import Dict, List, Set, Tuple

from algorithms.base import BaseAlgorithm

Pos = Tuple[int, int]


class Dijkstra(BaseAlgorithm):
    """
    Priority-queue expansion ordered by accumulated cost.

    On a uniform-weight maze this is equivalent to BFS, but the design
    generalises cleanly to weighted cells.  Stale heap entries are discarded
    via the standard "lazy deletion" pattern.
    """

    name = "Dijkstra's Algorithm"

    # ── Setup ─────────────────────────────────────────────────────────────────

    def _setup(self) -> None:
        # dist[pos] = best known cost to reach pos
        self._dist: Dict[Pos, float] = {self.start: 0.0}
        # Heap entries: (cost, pos)
        self._heap: List[Tuple[float, Pos]] = [(0.0, self.start)]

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

        cost, current = heapq.heappop(self._heap)
        self.state.current = current
        self.state.visited.add(current)
        self.state.nodes_explored += 1

        if current == self.goal:
            self._finish(found=True)
            return

        for nb in self.grid.neighbors(current):
            new_cost = cost + 1  # All edges have weight 1.
            if nb not in self._dist or new_cost < self._dist[nb]:
                self._dist[nb]      = new_cost
                self._came_from[nb] = current
                heapq.heappush(self._heap, (new_cost, nb))

        self._update_frontier()
        self._tick()
