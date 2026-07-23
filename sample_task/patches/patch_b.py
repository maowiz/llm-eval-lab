# Candidate patch B.
# Fixes the touching-intervals split, but drops the max() guard when
# extending a group — a classic LLM regression that survives happy-path
# testing and dies on contained intervals like (1, 10), (2, 3).


def merge_intervals(intervals):
    intervals = sorted(intervals)
    if not intervals:
        return []
    merged = [list(intervals[0])]
    for start, end in intervals[1:]:
        if start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = end
    return [tuple(x) for x in merged]
