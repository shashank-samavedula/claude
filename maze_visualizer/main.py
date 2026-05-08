"""
Maze Pathfinding Visualizer — entry point.

Application state machine
─────────────────────────

  GENERATING ──► IDLE ──► RUNNING ──► COMPLETE
                  ▲          │            │
                  │          ▼            │
                  │        PAUSED ────────┘
                  │
                  └── (N key or new_maze())

State transitions
─────────────────
  GENERATING → IDLE        Generator exhausted (maze fully carved).
  IDLE       → RUNNING     User presses ENTER or a digit key.
  RUNNING    → PAUSED      User presses SPACE.
  PAUSED     → RUNNING     User presses SPACE.
  RUNNING    → COMPLETE    Algorithm sets state.done = True.
  any        → GENERATING  User presses N.
  RUNNING/PAUSED/COMPLETE
             → RUNNING     User presses R (reset same algorithm on same maze).
"""
from __future__ import annotations

import sys
from typing import List, Optional, Type

import pygame

from algorithms.base import BaseAlgorithm
from algorithms.bfs       import BFS
from algorithms.dfs       import DFS
from algorithms.dijkstra  import Dijkstra
from algorithms.astar     import AStar
from algorithms.greedy    import Greedy
from maze.generator import MazeGenerator
from maze.grid      import Grid
from visualization.renderer import Renderer
from utils.constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GRID_PIXEL_W,
    SPEED_VALUES, DEFAULT_SPEED_IDX,
    ALGO_NAMES,
)

# Ordered registry of algorithm classes (index matches key 1–5).
ALGO_CLASSES: List[Type[BaseAlgorithm]] = [BFS, DFS, Dijkstra, AStar, Greedy]


class App:
    """Main application object — owns the event loop, state machine, and objects."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Maze Pathfinding Visualizer")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock  = pygame.time.Clock()

        # Core data objects.
        self.grid      = Grid()
        self.generator = MazeGenerator(self.grid)

        # Application state.
        self._app_state:    str = "GENERATING"
        self._selected_idx: int = 0           # 0 = BFS … 4 = Greedy
        self._speed_idx:    int = DEFAULT_SPEED_IDX

        # Active algorithm instance (None until user starts one).
        self._algo: Optional[BaseAlgorithm] = None

        # Maze-generation generator (yields display positions as they are carved).
        self._gen_iter  = self.generator.generate_animated()
        self._gen_pos:  Optional[tuple] = None   # last carved cell (for highlight)

        # pygame renderer.
        self._renderer = Renderer(self.screen, self.grid)

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self) -> None:
        """Start the event/render loop.  Blocks until the user quits."""
        while True:
            self.clock.tick(FPS)
            self._handle_events()
            self._update()
            self._render()
            pygame.display.flip()

    # ── Event handling ────────────────────────────────────────────────────────

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()

            elif event.type == pygame.MOUSEMOTION:
                self._renderer.update_panel_hover(event.pos[0], event.pos[1])

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos[0], event.pos[1])

            elif event.type == pygame.KEYDOWN:
                self._handle_key(event.key)

    def _handle_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            self._quit()

        # ── Digit keys 1–5: select and immediately start algorithm ────────────
        elif key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
            idx = key - pygame.K_1
            self._select_algo(idx)

        # ── ENTER: start (or restart) the selected algorithm ─────────────────
        elif key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
            if self._app_state not in ("GENERATING",):
                self._start_algo()

        # ── SPACE: pause / resume ─────────────────────────────────────────────
        elif key == pygame.K_SPACE:
            self._toggle_pause()

        # ── R: reset algorithm on the same maze ───────────────────────────────
        elif key == pygame.K_r:
            self._reset_algo()

        # ── N: generate a new maze ────────────────────────────────────────────
        elif key == pygame.K_n:
            self._new_maze()

        # ── Speed control ─────────────────────────────────────────────────────
        elif key == pygame.K_UP:
            self._speed_idx = min(len(SPEED_VALUES) - 1, self._speed_idx + 1)
        elif key == pygame.K_DOWN:
            self._speed_idx = max(0, self._speed_idx - 1)

    def _handle_click(self, mx: int, my: int) -> None:
        """Handle left-click on the side panel algorithm buttons."""
        if mx < GRID_PIXEL_W:
            return  # Click is on the grid, not the panel — ignore for now.
        # Panel-local x coordinate — not needed for button detection (full width).
        # The Panel class tracks which button is hovered; we just replicate the
        # hit-test here to translate clicks into algorithm selections.
        from visualization.ui import PAD, BH, HEADER_HEIGHT
        from utils.constants import PANEL_WIDTH
        px = mx - GRID_PIXEL_W
        py = my
        if not (PAD <= px <= PANEL_WIDTH - PAD):
            return
        # Approximate button y ranges (mirrors Panel._algo_btn_y logic).
        font_h = 13 + 4   # title font height + gap (matches Panel._draw_section_header)
        base_y = HEADER_HEIGHT + PAD + font_h
        for i in range(len(ALGO_NAMES)):
            btn_y = base_y + i * (BH + 4)
            if btn_y <= py <= btn_y + BH:
                self._select_algo(i)
                return

    # ── State transitions ─────────────────────────────────────────────────────

    def _select_algo(self, idx: int) -> None:
        """Select algorithm *idx* and start it if the maze is ready."""
        self._selected_idx = idx
        if self._app_state not in ("GENERATING",):
            self._start_algo()

    def _start_algo(self) -> None:
        """Instantiate and initialise the selected algorithm."""
        cls = ALGO_CLASSES[self._selected_idx]
        self._algo = cls(self.grid)
        self._algo.initialize()
        self._app_state = "RUNNING"

    def _reset_algo(self) -> None:
        """Re-initialise the current algorithm on the same maze."""
        if self._app_state in ("RUNNING", "PAUSED", "COMPLETE") and self._algo:
            cls = type(self._algo)
            self._algo = cls(self.grid)
            self._algo.initialize()
            self._app_state = "RUNNING"

    def _toggle_pause(self) -> None:
        if self._app_state == "RUNNING":
            self._app_state = "PAUSED"
        elif self._app_state == "PAUSED":
            self._app_state = "RUNNING"

    def _new_maze(self) -> None:
        """Reset everything and start animated generation of a new maze."""
        self._app_state = "GENERATING"
        self._algo      = None
        self._gen_pos   = None
        self._gen_iter  = self.generator.generate_animated()

    # ── Per-frame update ──────────────────────────────────────────────────────

    def _update(self) -> None:
        if self._app_state == "GENERATING":
            self._step_generation()
        elif self._app_state == "RUNNING":
            self._step_algorithm()

    def _step_generation(self) -> None:
        """Advance maze generation by several steps this frame."""
        # Run faster than the algorithm so generation feels snappy.
        steps = max(SPEED_VALUES[self._speed_idx] * 3, 6)
        for _ in range(steps):
            try:
                self._gen_pos = next(self._gen_iter)
            except StopIteration:
                self._gen_pos   = None
                self._app_state = "IDLE"
                break

    def _step_algorithm(self) -> None:
        """Advance the algorithm by several steps this frame."""
        if self._algo is None:
            return
        steps = SPEED_VALUES[self._speed_idx]
        for _ in range(steps):
            if self._algo.state.done:
                self._app_state = "COMPLETE"
                break
            self._algo.step()
            if self._algo.state.done:
                self._app_state = "COMPLETE"
                break

    # ── Render ────────────────────────────────────────────────────────────────

    def _render(self) -> None:
        algo_state = self._algo.state if self._algo else None
        self._renderer.draw(
            state         = algo_state,
            app_state     = self._app_state,
            selected_algo = self._selected_idx,
            speed_idx     = self._speed_idx,
            gen_pos       = self._gen_pos,
        )

    # ── Quit ──────────────────────────────────────────────────────────────────

    @staticmethod
    def _quit() -> None:
        pygame.quit()
        sys.exit(0)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    App().run()
