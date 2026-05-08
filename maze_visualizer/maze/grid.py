"""Grid data structure — the authoritative model of the maze."""
from __future__ import annotations

from typing import List, Tuple

from utils.constants import Cell, GRID_ROWS, GRID_COLS

Pos = Tuple[int, int]


class Grid:
    """
    2-D array of :class:`Cell` values.

    Coordinate convention: ``(row, col)`` with (0, 0) at the top-left.
    """

    def __init__(self, rows: int = GRID_ROWS, cols: int = GRID_COLS) -> None:
        self.rows = rows
        self.cols = cols
        self.cells: List[List[Cell]] = self._make_blank()
        # Start and goal are fixed at the top-left and bottom-right room cells.
        self.start: Pos = (1, 1)
        self.goal:  Pos = (rows - 2, cols - 2)

    # ── Factory helpers ───────────────────────────────────────────────────────

    def _make_blank(self) -> List[List[Cell]]:
        return [[Cell.WALL] * self.cols for _ in range(self.rows)]

    def reset(self) -> None:
        """Fill the entire grid with walls (preparation for re-generation)."""
        self.cells = self._make_blank()

    # ── Accessors ─────────────────────────────────────────────────────────────

    def in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.rows and 0 <= c < self.cols

    def get(self, r: int, c: int) -> Cell:
        return self.cells[r][c]

    def set(self, r: int, c: int, ct: Cell) -> None:
        self.cells[r][c] = ct

    def is_wall(self, r: int, c: int) -> bool:
        return self.cells[r][c] == Cell.WALL

    def is_passable(self, r: int, c: int) -> bool:
        return self.cells[r][c] != Cell.WALL

    # ── Graph interface ───────────────────────────────────────────────────────

    def neighbors(self, pos: Pos) -> List[Pos]:
        """Return passable 4-directional neighbours of *pos*."""
        r, c = pos
        result: List[Pos] = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if self.in_bounds(nr, nc) and self.is_passable(nr, nc):
                result.append((nr, nc))
        return result

    # ── Finalisation ──────────────────────────────────────────────────────────

    def mark_endpoints(self) -> None:
        """Paint the start and goal cells after maze generation completes."""
        sr, sc = self.start
        gr, gc = self.goal
        self.cells[sr][sc] = Cell.START
        self.cells[gr][gc] = Cell.GOAL
