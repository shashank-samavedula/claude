"""
Main pygame renderer.

Responsibilities
────────────────
  • Draw the maze grid (walls, corridors, start, goal).
  • Overlay algorithm state (visited, frontier, current node, solution path).
  • Render the header bar.
  • Compose the right-hand panel (delegated to :class:`~visualization.ui.Panel`).

Performance notes
─────────────────
  A 25 × 45 = 1125 cell grid at 60 fps is trivially fast for pygame.  We
  redraw every cell each frame rather than maintaining dirty-rect lists — this
  keeps the code simple while remaining well within budget.  If you scale to
  very large grids (> 100 × 100), switch to a dirty-surface approach.
"""
from __future__ import annotations

from typing import Optional, Tuple

import pygame

from algorithms.base import SearchState
from maze.grid import Grid
from utils.constants import (
    CELL_SIZE, GRID_ROWS, GRID_COLS,
    GRID_PIXEL_W, GRID_PIXEL_H,
    WINDOW_WIDTH, WINDOW_HEIGHT, PANEL_WIDTH,
    HEADER_HEIGHT,
    ALGO_NAMES,
    # Grid cell colours
    WALL_COLOR, PATH_COLOR, START_COLOR, GOAL_COLOR,
    FRONTIER_COLOR, VISITED_COLOR, CURRENT_COLOR, PATH_FOUND_COLOR, GEN_COLOR,
    # UI colours
    PANEL_BG, PANEL_FG, HEADER_BG, HEADER_FG, MUTED, ACCENT, SUCCESS, WARNING, DANGER,
    Cell,
)
from visualization.ui import Panel

Pos = Tuple[int, int]


class Renderer:
    """Handles all drawing operations for the application window."""

    def __init__(self, screen: pygame.Surface, grid: Grid) -> None:
        self.screen = screen
        self.grid   = grid
        self._panel = Panel()
        pygame.font.init()
        self._font_h1  = pygame.font.SysFont("consolas", 15, bold=True)
        self._font_sub = pygame.font.SysFont("consolas", 12)

    # ── Master draw call (called once per frame) ──────────────────────────────

    def draw(
        self,
        state:         Optional[SearchState],
        app_state:     str,
        selected_algo: int,
        speed_idx:     int,
        gen_pos:       Optional[Pos],
    ) -> None:
        """
        Compose the full frame.

        Parameters
        ----------
        state:
            Current :class:`SearchState` from the running algorithm, or
            ``None`` if no algorithm has been started yet.
        app_state:
            One of ``"GENERATING" | "IDLE" | "RUNNING" | "PAUSED" | "COMPLETE"``.
        selected_algo:
            Index (0–4) of the currently selected algorithm.
        speed_idx:
            Index into ``SPEED_LABELS`` / ``SPEED_VALUES``.
        gen_pos:
            Display-grid position of the cell most recently carved during
            animated maze generation, or ``None``.
        """
        self._draw_header(app_state, selected_algo)
        self._draw_grid(state, gen_pos)
        panel_surf = self._panel.draw(state, app_state, selected_algo, speed_idx)
        self.screen.blit(panel_surf, (GRID_PIXEL_W, 0))

    # ── Header bar ────────────────────────────────────────────────────────────

    def _draw_header(self, app_state: str, selected_algo: int) -> None:
        rect = pygame.Rect(0, 0, GRID_PIXEL_W, HEADER_HEIGHT)
        pygame.draw.rect(self.screen, HEADER_BG, rect)

        # Title
        title = self._font_h1.render("  Maze Pathfinding Visualizer", True, HEADER_FG)
        self.screen.blit(title, (4, 6))

        # Subtitle — show current algo or a hint
        if app_state == "GENERATING":
            sub_text = "Generating maze…  Press N at any time for a new maze"
        elif app_state == "IDLE":
            sub_text = "Maze ready.  Press 1–5 to pick an algorithm, then ENTER to start"
        else:
            algo = ALGO_NAMES[selected_algo]
            status_map = {
                "RUNNING":  f"▶  {algo}",
                "PAUSED":   f"⏸  {algo}  (paused — SPACE to resume)",
                "COMPLETE": f"✓  {algo}  complete",
            }
            sub_text = status_map.get(app_state, algo)

        sub = self._font_sub.render("  " + sub_text, True, MUTED)
        self.screen.blit(sub, (4, 26))

    # ── Grid ──────────────────────────────────────────────────────────────────

    def _draw_grid(
        self,
        state:   Optional[SearchState],
        gen_pos: Optional[Pos],
    ) -> None:
        """Draw every cell in the maze grid with the appropriate colour."""
        # Pre-compute sets for O(1) membership checks.
        visited_set  = state.visited  if state else set()
        frontier_set = state.frontier if state else set()
        path_set     = state.path_set if state else set()
        current      = state.current  if state else None

        for r in range(self.grid.rows):
            for c in range(self.grid.cols):
                color = self._cell_color(
                    r, c, visited_set, frontier_set, path_set, current, gen_pos
                )
                rect = pygame.Rect(
                    c * CELL_SIZE,
                    r * CELL_SIZE + HEADER_HEIGHT,
                    CELL_SIZE,
                    CELL_SIZE,
                )
                pygame.draw.rect(self.screen, color, rect)

    def _cell_color(
        self,
        r:            int,
        c:            int,
        visited:      set,
        frontier:     set,
        path_set:     set,
        current:      Optional[Pos],
        gen_pos:      Optional[Pos],
    ) -> Tuple[int, int, int]:
        """Return the display colour for cell ``(r, c)``."""
        cell_type = self.grid.get(r, c)
        pos = (r, c)

        # Start and goal are always rendered on top of any algorithm overlay.
        if cell_type == Cell.START:
            return START_COLOR
        if cell_type == Cell.GOAL:
            return GOAL_COLOR

        # Algorithm overlay (applied only to non-wall cells in practice, but
        # the set checks are cheap and the guard keeps logic simple).
        if cell_type != Cell.WALL:
            if pos in path_set:
                return PATH_FOUND_COLOR
            if pos == current:
                return CURRENT_COLOR
            if pos in frontier:
                return FRONTIER_COLOR
            if pos in visited:
                return VISITED_COLOR

        # Maze-generation animation highlight.
        if gen_pos and pos == gen_pos:
            return GEN_COLOR

        # Base cell colour.
        return WALL_COLOR if cell_type == Cell.WALL else PATH_COLOR

    # ── Panel hover forwarding ────────────────────────────────────────────────

    def update_panel_hover(self, mouse_x: int, mouse_y: int) -> None:
        """Forward the mouse position to the panel for button hover effects."""
        self._panel.update_hover(mouse_x, mouse_y, GRID_PIXEL_W)
