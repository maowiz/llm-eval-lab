"""The ORIGINAL buggy module under evaluation.

Bug: uses `>=` when deciding whether the next interval starts a new group, so
touching intervals like [1, 3] and [3, 5] are NOT merged (they should be).
Candidate fixes live in patches/ — the harness swaps them in and grades them.
"""


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = [list(intervals[0])]
    for start, end in intervals[1:]:
        if start >= merged[-1][1]:      # BUG: touching intervals ([1,3],[3,5]) split
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    return [tuple(x) for x in merged]
