"""A* Search — optimal with an admissible (Manhattan) heuristic."""
from __future__ import annotations

import heapq
from typing import Dict, List, Set, Tuple

from algorithms.base import BaseAlgorithm
from utils.helpers import manhattan

Pos = Tuple[int, int]


class AStar(BaseAlgorithm):
    """
    A* expands nodes ordered by f = g + h, where:
      g = cost from the start to this node (exact)
      h = Manhattan distance to the goal  (heuristic, admissible & consistent)

    This focuses exploration toward the goal and typically visits far fewer
    nodes than BFS or Dijkstra while still guaranteeing the shortest path.
    """

    name = "A* Search"

    # ── Setup ─────────────────────────────────────────────────────────────────

    def _setup(self) -> None:
        self._g: Dict[Pos, float] = {self.start: 0.0}
        h = manhattan(self.start, self.goal)
        # Heap entries: (f_score, g_score, pos) — g included for tie-breaking.
        self._heap: List[Tuple[float, float, Pos]] = [(h, 0.0, self.start)]

    def _frontier_snapshot(self) -> Set[Pos]:
        return {entry[2] for entry in self._heap} - self.state.visited

    # ── Step ──────────────────────────────────────────────────────────────────

    def step(self) -> None:
        if self.state.done:
            return

        # Drain stale entries.
        while self._heap and self._heap[0][2] in self.state.visited:
            heapq.heappop(self._heap)

        if not self._heap:
            self._finish(found=False)
            return

        _f, g, current = heapq.heappop(self._heap)
        self.state.current = current
        self.state.visited.add(current)
        self.state.nodes_explored += 1

        if current == self.goal:
            self._finish(found=True)
            return

        for nb in self.grid.neighbors(current):
            new_g = g + 1
            if nb not in self._g or new_g < self._g[nb]:
                self._g[nb]          = new_g
                self._came_from[nb]  = current
                h = manhattan(nb, self.goal)
                heapq.heappush(self._heap, (new_g + h, new_g, nb))

        self._update_frontier()
        self._tick()
