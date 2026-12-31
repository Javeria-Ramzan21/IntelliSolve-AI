"""Every test here runs on all three solvers."""

import copy

import pytest

from algorithms import backtracking, forward_checking, mrv_solver
from core.metrics import SolveStatus
from core.validator import is_solved, preserves_givens


@pytest.fixture(params=[backtracking, mrv_solver, forward_checking],
                ids=["basic", "mrv", "forward_checking"])
def solver(request):
    return request.param


def assert_solved(result, puzzle):
    assert result.status is SolveStatus.SOLVED
    assert is_solved(result.solution)
    assert preserves_givens(puzzle, result.solution)


def test_finds_the_published_solution(solver, puzzle, solution):
    result = solver.solve(puzzle)
    assert_solved(result, puzzle)
    assert result.solution == solution
    assert result.algorithm == solver.NAME
    assert result.metrics.elapsed_seconds > 0


def test_hard_puzzle(solver, hard_puzzle):
    assert_solved(solver.solve(hard_puzzle), hard_puzzle)


def test_unsolvable_puzzle(solver, unsolvable_puzzle):
    result = solver.solve(unsolvable_puzzle)
    assert result.status is SolveStatus.UNSOLVABLE
    assert result.solution is None


def test_completed_puzzle(solver, solution):
    result = solver.solve(solution)
    assert result.solution == solution
    assert (result.metrics.nodes, result.metrics.backtracks) == (1, 0)


def test_empty_puzzle_returns_one_of_many_solutions(solver, empty_grid):
    assert_solved(solver.solve(empty_grid), empty_grid)


def test_original_puzzle_is_not_changed(solver, puzzle, unsolvable_puzzle):
    for grid in (puzzle, unsolvable_puzzle):
        before = copy.deepcopy(grid)
        solver.solve(grid)
        assert grid == before


def test_duplicate_givens_are_rejected(solver, puzzle):
    puzzle[0][2] = 5  # Row 1 already has a 5
    with pytest.raises(ValueError, match="appears 2 times"):
        solver.solve(puzzle)


def test_invalid_value_is_rejected(solver, puzzle):
    puzzle[0][2] = 12
    with pytest.raises(ValueError, match="Invalid value"):
        solver.solve(puzzle)


def test_time_limit_is_reported(solver, puzzle):
    result = solver.solve(puzzle, time_limit=0)
    assert result.status is SolveStatus.LIMIT_REACHED
    assert result.solution is None
