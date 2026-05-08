# Maze Pathfinding Visualizer

An interactive, educational Python application that generates random mazes and visualises
five classic graph-search algorithms in real time.

---

## Screenshots

*(Run the application and press **N** to generate a new maze, then **1–5** to watch each algorithm.)*

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  Maze Pathfinding Visualizer   ▶  A* Search                                 │
├──────────────────────────────────────────────────────┬──────────────────────┤
│                                                      │ ALGORITHMS           │
│   ██████████████████████     ██  ██████ ██   ██      │ [1] BFS              │
│   ██  ░░  ██░░░░░░░░  ██  ░░  ░░░░  ░░ ░░   ░░      │ [2] DFS              │
│   ██ ███████ ██████  ░░░░  ██ ████ ███ ██   ██       │ [3] Dijkstra         │
│   ░░ ░░ ░░░░ ░░[S]░░  ██ ░░  ░░   ░░░ ░░   ░░       │ [4] A* ◀ active      │
│      ██ ████ ██████   ██  ██ ████ ███ ██   ██        │ [5] Greedy           │
│   ...  (yellow path from S to G)  ... [G]            │                      │
│                                                      │ STATISTICS           │
│                                                      │ Explored   87 nodes  │
│                                                      │ Path       43 cells  │
└──────────────────────────────────────────────────────┴──────────────────────┘
```

---

## Features

- **Animated maze generation** — Recursive backtracking carves a unique, fully-connected maze each run.
- **5 algorithms** — BFS, DFS, Dijkstra, A\*, and Greedy Best-First, each with distinct exploration patterns.
- **Live statistics** — Nodes explored, frontier size, path length, and runtime update every frame.
- **Adjustable speed** — From x1 (step-by-step) to x50 (instant).
- **Full keyboard control** — No menus to navigate; everything is a single keypress.
- **Color-coded overlay** — Walls, corridors, explored, frontier, current node, and solution path each have distinct colours.

---

## Installation

```bash
# 1. Clone / download the project
cd maze_visualizer

# 2. Create a virtual environment (optional but recommended)
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python main.py
```

**Requirements:** Python 3.11+, pygame 2.5+

---

## Controls

| Key        | Action                                      |
|------------|---------------------------------------------|
| `1` – `5`  | Select algorithm and start immediately      |
| `ENTER`    | Start (or restart) the selected algorithm   |
| `SPACE`    | Pause / Resume                              |
| `R`        | Reset algorithm on the same maze            |
| `N`        | Generate a brand-new maze                   |
| `↑` / `↓`  | Increase / decrease animation speed         |
| `ESC`      | Quit                                        |

---

## Color Legend

| Color       | Meaning                     |
|-------------|-----------------------------|
| ⬛ Black    | Wall                        |
| ⬜ White    | Open corridor               |
| 🟩 Green    | Start node                  |
| 🟥 Red      | Goal node                   |
| 🔵 Blue     | Frontier (open set)         |
| 🩵 Light blue | Explored / visited nodes  |
| 🟠 Orange   | Currently expanding node    |
| 🟨 Yellow   | Solution path               |
| 🟣 Purple   | Maze generation highlight   |

---

## Algorithm Explanations

### 1 · Breadth-First Search (BFS)
Explores nodes layer by layer outward from the start using a **FIFO queue**.
Every node at distance *d* is visited before any node at distance *d+1*, so BFS
**always finds the shortest path** on an unweighted graph.
- Time: O(V + E)  ·  Space: O(V)

### 2 · Depth-First Search (DFS)
Dives as deep as possible along one path before backtracking, using a **LIFO
stack**.  Explores far from the start very quickly but the path found is
typically *much* longer than optimal.  Great for spotting long corridors.
- Time: O(V + E)  ·  Space: O(V)

### 3 · Dijkstra's Algorithm
Expands nodes in order of **accumulated cost** (g-score) using a min-heap.
On a uniform-weight maze this behaves identically to BFS, but the design
extends naturally to weighted cells.  Guarantees the shortest path.
- Time: O((V + E) log V)  ·  Space: O(V)

### 4 · A\* Search
Combines Dijkstra's cost-so-far with a **Manhattan-distance heuristic** (h).
Each node's priority is f = g + h.  Because the heuristic is admissible
(never overestimates), A\* is **optimal** and typically explores far fewer
nodes than BFS or Dijkstra.
- Time: O(b^d) best case  ·  Space: O(V)

### 5 · Greedy Best-First Search
Prioritises nodes purely by **heuristic distance to the goal** — ignoring
cost already paid.  Rushes toward the goal very quickly in open areas but
can be trapped by dead ends and does **not** guarantee the shortest path.
- Time: O(b^m)  ·  Space: O(V)

---

## Project Structure

```
maze_visualizer/
├── main.py                   # Entry point and application state machine
│
├── maze/
│   ├── grid.py               # 2-D cell array; neighbours(), mark_endpoints()
│   └── generator.py          # Recursive-backtracking maze generator (instant & animated)
│
├── algorithms/
│   ├── base.py               # BaseAlgorithm + SearchState dataclass
│   ├── bfs.py
│   ├── dfs.py
│   ├── dijkstra.py
│   ├── astar.py
│   └── greedy.py
│
├── visualization/
│   ├── renderer.py           # pygame drawing; grid overlay; header
│   └── ui.py                 # Side panel: buttons, stats, legend, controls
│
└── utils/
    ├── constants.py          # Colours, dimensions, speed table, Cell enum
    └── helpers.py            # manhattan(), reconstruct_path(), format_time()
```

---

## Extending the Project

**Add a new algorithm:**
1. Create `algorithms/my_algo.py` subclassing `BaseAlgorithm`.
2. Implement `_setup()`, `step()`, and `_frontier_snapshot()`.
3. Append the class to `ALGO_CLASSES` in `main.py` and its name to `ALGO_NAMES` in `constants.py`.

**Change the grid size:**
Edit `GRID_ROWS` and `GRID_COLS` in `utils/constants.py` (both must be odd integers ≥ 5).

**Add weighted cells:**
Give `Grid.neighbors()` a cost return value and update Dijkstra / A\* to use it.

---

## Future Improvements

- Side-by-side algorithm comparison mode
- Diagonal movement toggle
- Selectable heuristics (Euclidean, Chebyshev)
- Save / load maze to file
- Bidirectional BFS
- Weighted random cells
- Dark / light theme toggle
- WASM / browser port via pygbag
