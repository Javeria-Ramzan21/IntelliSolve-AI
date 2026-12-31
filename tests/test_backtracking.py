"""Tests for the parts special to Basic Backtracking."""

from algorithms.backtracking import find_next_empty_cell, solve
from core.metrics import SolveStatus


def test_next_empty_cell_is_in_reading_order(puzzle, solution):
    assert find_next_empty_cell(puzzle) == (0, 2)
    assert find_next_empty_cell(solution) is None


def test_counts_worked_out_by_hand(solution):
    # Two empty cells, each with one possible number:
    # 3 states (start, after 1st move, after 2nd move) and nothing undone.
    solution[0][0] = solution[8][8] = 0
    metrics = solve(solution).metrics
    assert (metrics.nodes, metrics.backtracks) == (3, 0)


def test_slow_puzzle_stops_at_the_time_limit(slow_puzzle):
    result = solve(slow_puzzle, time_limit=0.2)
    assert result.status is SolveStatus.LIMIT_REACHED
    assert result.solution is None
    assert result.metrics.nodes > 0
