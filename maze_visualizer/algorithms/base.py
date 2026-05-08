"""
Abstract base class shared by all search algorithms.

Each concrete algorithm must implement:
  • ``_setup()``             — initialise algorithm-specific data structures
  • ``step()``               — expand exactly one node and update ``self.state``
  • ``_frontier_snapshot()`` — return the current frontier as a plain set

The :class:`SearchState` dataclass is the sole communication channel between
an algorithm and the renderer.  The renderer reads it every frame; it never
calls algorithm methods directly other than ``step()``.
"""
from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

from maze.grid import Grid
from utils.helpers import reconstruct_path

Pos = Tuple[int, int]


@dataclass
class SearchState:
    """Live snapshot of algorithm progress — consumed by the renderer."""
    visited:        Set[Pos]      = field(default_factory=set)
    frontier:       Set[Pos]      = field(default_factory=set)
    current:        Optional[Pos] = None
    path:           List[Pos]     = field(default_factory=list)
    path_set:       Set[Pos]      = field(default_factory=set)   # O(1) membership
    done:           bool          = False
    found:          bool          = False
    nodes_explored: int           = 0
    frontier_size:  int           = 0
    path_length:    int           = 0
    elapsed:        float         = 0.0    # wall-clock seconds


class BaseAlgorithm(ABC):
    """
    Template for maze-solving algorithms.

    Usage pattern::

        algo = BFS(grid)
        algo.initialize()
        while not algo.state.done:
            algo.step()          # called once per frame (or N times at speed x N)
    """

    #: Human-readable name shown in the statistics panel.
    name: str = "Algorithm"

    def __init__(self, grid: Grid) -> None:
        self.grid  = grid
        self.start: Pos = grid.start
        self.goal:  Pos = grid.goal
        self.state = SearchState()
        self._came_from: Dict[Pos, Optional[Pos]] = {}
        self._t0: float = 0.0

    # ── Public API ────────────────────────────────────────────────────────────

    def initialize(self) -> None:
        """Reset all state and seed the frontier with the start node."""
        self.state = SearchState()
        self._came_from = {self.start: None}
        self._t0 = time.perf_counter()
        self._setup()
        self.state.frontier      = self._frontier_snapshot()
        self.state.frontier_size = len(self.state.frontier)

    @abstractmethod
    def step(self) -> None:
        """Expand one node.  Must update ``self.state`` in-place."""

    # ── Helpers available to subclasses ───────────────────────────────────────

    def _tick(self) -> None:
        """Refresh the elapsed timer.  Call at the end of every ``step()``."""
        self.state.elapsed = time.perf_counter() - self._t0

    def _finish(self, found: bool) -> None:
        """Seal the algorithm as complete and (if found) build the path."""
        self.state.done     = found or True   # always mark done
        self.state.found    = found
        self._tick()
        self.state.frontier.clear()
        self.state.frontier_size = 0
        if found:
            self.state.path     = reconstruct_path(self._came_from, self.start, self.goal)
            self.state.path_set = set(self.state.path)
            self.state.path_length = len(self.state.path)

    def _update_frontier(self) -> None:
        """Refresh the frontier snapshot and its size.  Call after mutating."""
        self.state.frontier      = self._frontier_snapshot()
        self.state.frontier_size = len(self.state.frontier)

    # ── Abstract internals ────────────────────────────────────────────────────

    @abstractmethod
    def _setup(self) -> None:
        """Initialise algorithm-specific data structures (heap, queue, stack…)."""

    @abstractmethod
    def _frontier_snapshot(self) -> Set[Pos]:
        """Return the current open set / frontier as a plain ``set``."""
