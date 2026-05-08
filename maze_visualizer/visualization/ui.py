"""
UI components for the right-hand statistics panel.

All drawing is done on a pre-allocated Surface that is then blitted onto the
main screen, avoiding full-window redraws every frame.
"""
from __future__ import annotations

from typing import List, Optional, Tuple

import pygame

from utils.constants import (
    ALGO_NAMES, ALGO_DESCRIPTIONS,
    PANEL_WIDTH, WINDOW_HEIGHT, HEADER_HEIGHT,
    PANEL_BG, PANEL_FG, HEADER_BG, HEADER_FG,
    BTN_BG, BTN_HOVER, BTN_ACTIVE,
    ACCENT, SUCCESS, WARNING, DANGER, MUTED, DIVIDER,
    SPEED_LABELS,
    WALL_COLOR, PATH_COLOR, START_COLOR, GOAL_COLOR,
    FRONTIER_COLOR, VISITED_COLOR, CURRENT_COLOR, PATH_FOUND_COLOR,
)
from utils.helpers import format_time

Pos = Tuple[int, int]

# Padding / sizing constants local to the panel.
PAD   = 12
BPAD  = 6    # button padding
BH    = 30   # button height
BW    = PANEL_WIDTH - 2 * PAD


class Panel:
    """Renders the complete right-hand statistics and controls panel."""

    def __init__(self) -> None:
        pygame.font.init()
        self.surface = pygame.Surface((PANEL_WIDTH, WINDOW_HEIGHT))
        self._font_title  = pygame.font.SysFont("consolas", 13, bold=True)
        self._font_body   = pygame.font.SysFont("consolas", 12)
        self._font_small  = pygame.font.SysFont("consolas", 10)
        self._font_key    = pygame.font.SysFont("consolas", 11, bold=True)

        # Track which algo button the mouse is hovering over.
        self._hovered_btn: int = -1

    # ── Public API ────────────────────────────────────────────────────────────

    def update_hover(self, mouse_x: int, mouse_y: int, grid_pixel_w: int) -> None:
        """Update button hover state given the global mouse position."""
        # Convert to panel-local coordinates.
        px = mouse_x - grid_pixel_w
        py = mouse_y
        self._hovered_btn = -1
        for i in range(len(ALGO_NAMES)):
            btn_y = self._algo_btn_y(i)
            if PAD <= px <= PAD + BW and btn_y <= py <= btn_y + BH:
                self._hovered_btn = i
                break

    def draw(
        self,
        state: Optional[object],   # SearchState or None
        app_state: str,
        selected_algo: int,
        speed_idx: int,
    ) -> pygame.Surface:
        """Redraw and return the panel surface."""
        s = self.surface
        s.fill(PANEL_BG)

        y = HEADER_HEIGHT + PAD
        y = self._draw_section_header(s, y, "ALGORITHMS")
        y = self._draw_algo_buttons(s, y, selected_algo, app_state)
        y = self._draw_divider(s, y)

        y = self._draw_section_header(s, y, "SPEED")
        y = self._draw_speed_row(s, y, speed_idx)
        y = self._draw_divider(s, y)

        y = self._draw_section_header(s, y, "STATISTICS")
        y = self._draw_stats(s, y, state, app_state, selected_algo)
        y = self._draw_divider(s, y)

        y = self._draw_section_header(s, y, "LEGEND")
        y = self._draw_legend(s, y)
        y = self._draw_divider(s, y)

        y = self._draw_section_header(s, y, "CONTROLS")
        self._draw_controls(s, y)

        return s

    # ── Section helpers ───────────────────────────────────────────────────────

    def _draw_section_header(self, s: pygame.Surface, y: int, text: str) -> int:
        label = self._font_title.render(text, True, ACCENT)
        s.blit(label, (PAD, y))
        return y + label.get_height() + 4

    def _draw_divider(self, s: pygame.Surface, y: int) -> int:
        y += 6
        pygame.draw.line(s, DIVIDER, (PAD, y), (PANEL_WIDTH - PAD, y))
        return y + 8

    # ── Algorithm buttons ─────────────────────────────────────────────────────

    def _algo_btn_y(self, idx: int) -> int:
        """Return the top-y of algo button *idx* in panel-local coordinates."""
        base = HEADER_HEIGHT + PAD + self._font_title.get_height() + 4
        return base + idx * (BH + 4)

    def _draw_algo_buttons(
        self, s: pygame.Surface, y: int, selected: int, app_state: str
    ) -> int:
        for i, name in enumerate(ALGO_NAMES):
            rect = pygame.Rect(PAD, y, BW, BH)
            if i == selected and app_state not in ("GENERATING",):
                color = BTN_ACTIVE
            elif i == self._hovered_btn:
                color = BTN_HOVER
            else:
                color = BTN_BG
            pygame.draw.rect(s, color, rect, border_radius=4)

            # Key badge
            key_surf = self._font_key.render(str(i + 1), True, MUTED)
            s.blit(key_surf, (rect.x + BPAD, rect.y + (BH - key_surf.get_height()) // 2))

            # Algorithm name
            name_surf = self._font_body.render(name, True, PANEL_FG)
            s.blit(name_surf, (rect.x + 20, rect.y + (BH - name_surf.get_height()) // 2))

            y += BH + 4
        return y

    # ── Speed row ─────────────────────────────────────────────────────────────

    def _draw_speed_row(self, s: pygame.Surface, y: int, speed_idx: int) -> int:
        label = self._font_body.render(
            f"Steps/frame:  {SPEED_LABELS[speed_idx]}      ↑ / ↓ to change",
            True, PANEL_FG,
        )
        s.blit(label, (PAD, y))
        return y + label.get_height() + 6

    # ── Statistics panel ──────────────────────────────────────────────────────

    def _draw_stats(
        self,
        s: pygame.Surface,
        y: int,
        state: Optional[object],
        app_state: str,
        selected_algo: int,
    ) -> int:
        def row(key: str, value: str, colour: Tuple = PANEL_FG) -> None:
            nonlocal y
            k_surf = self._font_body.render(f"{key:<16}", True, MUTED)
            v_surf = self._font_body.render(value, True, colour)
            s.blit(k_surf, (PAD, y))
            s.blit(v_surf, (PAD + k_surf.get_width(), y))
            y += k_surf.get_height() + 3

        # Status
        status_map = {
            "GENERATING": ("Generating…", WARNING),
            "IDLE":       ("Ready",       ACCENT),
            "RUNNING":    ("Running",     SUCCESS),
            "PAUSED":     ("Paused",      WARNING),
            "COMPLETE":   ("Complete",    SUCCESS),
        }
        status_text, status_color = status_map.get(app_state, ("Unknown", MUTED))
        if app_state == "COMPLETE" and state and not state.found:  # type: ignore[union-attr]
            status_text, status_color = "No path found", DANGER
        row("Status", status_text, status_color)

        if state is not None:
            row("Explored", f"{state.nodes_explored:,} nodes")          # type: ignore
            row("Frontier", f"{state.frontier_size:,} nodes")            # type: ignore
            pl = state.path_length if state.found else "—"               # type: ignore
            row("Path length", f"{pl}" + (" cells" if state.found else ""))  # type: ignore
            row("Runtime", format_time(state.elapsed))                   # type: ignore
        else:
            row("Explored", "—")
            row("Frontier", "—")
            row("Path length", "—")
            row("Runtime", "—")

        return y

    # ── Legend ────────────────────────────────────────────────────────────────

    def _draw_legend(self, s: pygame.Surface, y: int) -> int:
        entries = [
            (START_COLOR,      "Start"),
            (GOAL_COLOR,       "Goal"),
            (VISITED_COLOR,    "Explored"),
            (FRONTIER_COLOR,   "Frontier"),
            (CURRENT_COLOR,    "Expanding"),
            (PATH_FOUND_COLOR, "Solution path"),
            (WALL_COLOR,       "Wall"),
            (PATH_COLOR,       "Corridor"),
        ]
        swatch = 12
        for color, label in entries:
            pygame.draw.rect(s, color, (PAD, y + 1, swatch, swatch), border_radius=2)
            if color == PATH_COLOR:  # white swatch needs a border
                pygame.draw.rect(s, MUTED, (PAD, y + 1, swatch, swatch), 1, border_radius=2)
            txt = self._font_small.render(label, True, PANEL_FG)
            s.blit(txt, (PAD + swatch + 6, y))
            y += txt.get_height() + 4
        return y

    # ── Controls hint ─────────────────────────────────────────────────────────

    def _draw_controls(self, s: pygame.Surface, y: int) -> int:
        bindings = [
            ("SPACE",   "Pause / Resume"),
            ("ENTER",   "Start algorithm"),
            ("R",       "Reset algorithm"),
            ("N",       "New maze"),
            ("1 – 5",   "Select algorithm"),
            ("↑ / ↓",   "Adjust speed"),
            ("ESC",     "Quit"),
        ]
        for key, desc in bindings:
            k_surf = self._font_key.render(f"{key:<8}", True, ACCENT)
            d_surf = self._font_small.render(desc, True, MUTED)
            s.blit(k_surf, (PAD, y))
            s.blit(d_surf, (PAD + k_surf.get_width() + 4, y + 1))
            y += max(k_surf.get_height(), d_surf.get_height()) + 3
        return y
