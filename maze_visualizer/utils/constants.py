"""Global constants — colours, geometry, and algorithm registry."""
from enum import IntEnum


# ── Colour palette (Tailwind-inspired) ──────────────────────────────────────

# Grid cell colours
WALL_COLOR       = (15,  23,  42)   # slate-950  – near-black walls
PATH_COLOR       = (248, 250, 252)  # slate-50   – bright corridors
START_COLOR      = (34,  197, 94)   # green-500
GOAL_COLOR       = (239, 68,  68)   # red-500
FRONTIER_COLOR   = (59,  130, 246)  # blue-500   – open set
VISITED_COLOR    = (147, 197, 253)  # blue-300   – explored nodes
CURRENT_COLOR    = (249, 115, 22)   # orange-500 – node being expanded
PATH_FOUND_COLOR = (253, 224, 71)   # yellow-300 – solution path
GEN_COLOR        = (168, 85,  247)  # purple-500 – maze generation highlight

# UI colours
PANEL_BG   = (17,  24,  39)   # gray-900
PANEL_FG   = (243, 244, 246)  # gray-100
HEADER_BG  = (31,  41,  55)   # gray-800
HEADER_FG  = (229, 231, 235)  # gray-200
BTN_BG     = (55,  65,  81)   # gray-700
BTN_HOVER  = (75,  85,  99)   # gray-600
BTN_ACTIVE = (79,  70,  229)  # indigo-600
ACCENT     = (99,  102, 241)  # indigo-500
SUCCESS    = (34,  197, 94)   # green-500
WARNING    = (251, 191, 36)   # amber-400
DANGER     = (239, 68,  68)   # red-500
MUTED      = (107, 114, 128)  # gray-500
DIVIDER    = (55,  65,  81)   # gray-700


# ── Grid geometry ────────────────────────────────────────────────────────────

CELL_SIZE = 20      # pixels per cell
GRID_ROWS = 25      # total display rows (must be odd ≥ 5)
GRID_COLS = 45      # total display cols (must be odd ≥ 5)


# ── Window layout ─────────────────────────────────────────────────────────────

PANEL_WIDTH   = 270
HEADER_HEIGHT = 46
GRID_PIXEL_W  = GRID_COLS * CELL_SIZE       # 900 px
GRID_PIXEL_H  = GRID_ROWS * CELL_SIZE       # 500 px
WINDOW_WIDTH  = GRID_PIXEL_W + PANEL_WIDTH  # 1170 px
WINDOW_HEIGHT = GRID_PIXEL_H + HEADER_HEIGHT  # 546 px

FPS = 60


# ── Animation speed ───────────────────────────────────────────────────────────

SPEED_LABELS     = ["x1", "x2", "x5", "x10", "x25", "x50"]
SPEED_VALUES     = [1,    2,    5,    10,    25,    50  ]  # algorithm steps per frame
DEFAULT_SPEED_IDX = 2                                       # x5


# ── Cell types ────────────────────────────────────────────────────────────────

class Cell(IntEnum):
    WALL  = 0
    PATH  = 1
    START = 2
    GOAL  = 3


# ── Algorithm registry ────────────────────────────────────────────────────────

ALGO_NAMES = [
    "Breadth-First Search",
    "Depth-First Search",
    "Dijkstra's Algorithm",
    "A* Search",
    "Greedy Best-First",
]

ALGO_DESCRIPTIONS = [
    "Explores nodes layer-by-layer.  Guarantees the shortest path on unweighted graphs.",
    "Explores as deep as possible first.  Fast but does NOT guarantee shortest path.",
    "Uses cost-so-far to find optimal path.  Equivalent to BFS on uniform-weight grids.",
    "Combines cost-so-far + Manhattan heuristic.  Optimal and highly efficient.",
    "Prioritises heuristic only.  Very fast but may miss the shortest path.",
]
