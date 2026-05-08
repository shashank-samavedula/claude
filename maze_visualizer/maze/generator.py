"""
Maze generation using Recursive Backtracking (iterative DFS wall-carving).

The *display* grid is (GRID_ROWS × GRID_COLS) with both dimensions odd.

Layout inside the display grid
───────────────────────────────
  • Room cells live at display positions (2·r + 1, 2·c + 1).
  • Wall cells between adjacent rooms sit at the even intermediate positions.
  • The outer border is always solid wall.

Example (5 × 9 display grid — 2 × 4 room grid):
  W W W W W W W W W
  W R W R W R W R W
  W W W W W W W W W
  W R W R W R W R W
  W W W W W W W W W

Generation carves passages by converting wall cells to PATH cells.
"""
from __future__ import annotations

import random
from typing import Generator, List, Tuple

from maze.grid import Grid
from utils.constants import Cell

Pos = Tuple[int, int]

# The four cardinal directions in room-grid coordinates.
_DIRS: List[Tuple[int, int]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class MazeGenerator:
    """Carves a *perfect* maze (no loops, fully connected) into *grid*."""

    def __init__(self, grid: Grid) -> None:
        self.grid = grid

    # ── Public API ────────────────────────────────────────────────────────────

    def generate(self) -> None:
        """Carve the maze instantly (no animation)."""
        self.grid.reset()
        for _ in self._carve(animated=False):
            pass
        self.grid.mark_endpoints()

    def generate_animated(self) -> Generator[Pos, None, None]:
        """
        Carve the maze step-by-step.

        Yields the display-grid position of each cell as it is opened so the
        renderer can highlight it in real time.
        """
        self.grid.reset()
        yield from self._carve(animated=True)
        self.grid.mark_endpoints()

    # ── Internal ──────────────────────────────────────────────────────────────

    def _room_grid_size(self) -> Tuple[int, int]:
        """Return (room_rows, room_cols) — the logical room grid dimensions."""
        return (self.grid.rows - 1) // 2, (self.grid.cols - 1) // 2

    @staticmethod
    def _to_display(rr: int, rc: int) -> Pos:
        """Convert room-grid coordinates to display-grid coordinates."""
        return rr * 2 + 1, rc * 2 + 1

    def _carve(self, animated: bool) -> Generator[Pos, None, None]:
        """
        Iterative recursive-backtracking core.

        Maintains an explicit stack to avoid Python's recursion limit on large
        grids.  Yields each newly opened display cell when *animated* is True.
        """
        room_rows, room_cols = self._room_grid_size()
        visited: List[List[bool]] = [[False] * room_cols for _ in range(room_rows)]

        # Seed from the top-left room.
        start_rr, start_rc = 0, 0
        visited[start_rr][start_rc] = True
        dr, dc = self._to_display(start_rr, start_rc)
        self.grid.set(dr, dc, Cell.PATH)
        if animated:
            yield (dr, dc)

        stack: List[Pos] = [(start_rr, start_rc)]

        while stack:
            rr, rc = stack[-1]

            # Collect unvisited room neighbours in a shuffled order.
            dirs = _DIRS[:]
            random.shuffle(dirs)

            moved = False
            for d_rr, d_rc in dirs:
                nr, nc = rr + d_rr, rc + d_rc
                if 0 <= nr < room_rows and 0 <= nc < room_cols and not visited[nr][nc]:
                    visited[nr][nc] = True

                    # Open the wall between the current room and the neighbour.
                    wall_r = rr * 2 + 1 + d_rr
                    wall_c = rc * 2 + 1 + d_rc
                    self.grid.set(wall_r, wall_c, Cell.PATH)
                    if animated:
                        yield (wall_r, wall_c)

                    # Open the new room itself.
                    ndr, ndc = self._to_display(nr, nc)
                    self.grid.set(ndr, ndc, Cell.PATH)
                    if animated:
                        yield (ndr, ndc)

                    stack.append((nr, nc))
                    moved = True
                    break  # Only one neighbour per iteration (backtracking).

            if not moved:
                stack.pop()
