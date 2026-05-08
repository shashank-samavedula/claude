"""Depth-First Search — explores deep paths first; does NOT guarantee shortest path."""
from __future__ import annotations

from typing import List, Set, Tuple

from algorithms.base import BaseAlgorithm

Pos = Tuple[int, int]


class DFS(BaseAlgorithm):
    """
    LIFO stack expansion.

    Dives as deep as possible along each branch before backtracking.  The path
    found is typically much longer than optimal.  Visually interesting because
    it carves long winding corridors.
    """

    name = "Depth-First Search"

    # ── Setup ─────────────────────────────────────────────────────────────────

    def _setup(self) -> None:
        self._stack: List[Pos] = [self.start]

    def _frontier_snapshot(self) -> Set[Pos]:
        # Show stack contents minus already-visited nodes for a cleaner display.
        return set(self._stack) - self.state.visited

    # ── Step ──────────────────────────────────────────────────────────────────

    def step(self) -> None:
        if self.state.done:
            return

        # Skip stale entries (nodes pushed multiple times before being visited).
        while self._stack and self._stack[-1] in self.state.visited:
            self._stack.pop()

        if not self._stack:
            self._finish(found=False)
            return

        current = self._stack.pop()
        self.state.current = current
        self.state.visited.add(current)
        self.state.nodes_explored += 1

        if current == self.goal:
            self._finish(found=True)
            return

        for nb in self.grid.neighbors(current):
            if nb not in self.state.visited and nb not in self._came_from:
                self._came_from[nb] = current
                self._stack.append(nb)

        self._update_frontier()
        self._tick()
