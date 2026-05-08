"""Shared utility functions."""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

Pos = Tuple[int, int]


def manhattan(a: Pos, b: Pos) -> int:
    """Return the Manhattan distance between two grid positions."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def reconstruct_path(
    came_from: Dict[Pos, Optional[Pos]],
    start: Pos,
    goal: Pos,
) -> List[Pos]:
    """Walk *came_from* backwards from *goal* to *start* and return the path."""
    path: List[Pos] = []
    node: Optional[Pos] = goal
    while node is not None:
        path.append(node)
        node = came_from.get(node)
    path.reverse()
    # Safety: if the path doesn't start at start, return empty to signal failure.
    if not path or path[0] != start:
        return []
    return path


def format_time(seconds: float) -> str:
    """Format a duration in seconds to a human-readable string."""
    if seconds < 0.001:
        return f"{seconds * 1_000_000:.0f} µs"
    if seconds < 1.0:
        return f"{seconds * 1_000:.1f} ms"
    return f"{seconds:.2f} s"
