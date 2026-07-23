"""Candidate patch A.

Fixes the boundary condition: a new group starts only when there is a real
gap (`start > current_end`), so touching intervals are merged. Keeps the
`max()` guard so contained intervals cannot shrink the current group.
"""

from typing import Iterable, List, Tuple


def merge_intervals(intervals: Iterable[Tuple[int, int]]) -> List[Tuple[int, int]]:
    intervals = sorted(intervals)
    if not intervals:
        return []
    merged = [list(intervals[0])]
    for start, end in intervals[1:]:
        if start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    return [tuple(x) for x in merged]
