import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from intervals import merge_intervals  # noqa: E402  (module under evaluation)


# ---- core behavior -------------------------------------------------------

def test_disjoint_stay_separate():
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]


def test_overlapping_merge():
    assert merge_intervals([(1, 4), (3, 6)]) == [(1, 6)]


def test_unsorted_input():
    assert merge_intervals([(5, 7), (1, 3), (2, 4)]) == [(1, 4), (5, 7)]


def test_touching_intervals_merge():
    # the original bug: touching intervals must merge
    assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]


# ---- edge cases (prefix `test_edge_` feeds the rubric's edge bucket) -----

def test_edge_empty_input():
    assert merge_intervals([]) == []


def test_edge_single_interval():
    assert merge_intervals([(2, 9)]) == [(2, 9)]


def test_edge_contained_interval_does_not_shrink():
    # a group must never shrink when a contained interval arrives
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]


def test_edge_chain_collapses_to_one():
    assert merge_intervals([(1, 2), (2, 3), (3, 4), (4, 5)]) == [(1, 5)]
