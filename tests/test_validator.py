"""Tests for puzzle validation and its messages."""

import pytest

from core.validator import is_solved, preserves_givens, validate_puzzle


def test_correct_grids_are_valid(puzzle, solution, empty_grid):
    for grid in (puzzle, solution, empty_grid):
        result = validate_puzzle(grid)
        assert result.is_valid
        assert result.errors == []


@pytest.mark.parametrize("cells, place", [
    (((0, 0), (0, 8)), "row 1"),
    (((0, 0), (8, 0)), "column 1"),
    (((0, 0), (1, 1)), "box 1"),
])
def test_duplicates_are_reported(empty_grid, cells, place):
    for r, c in cells:
        empty_grid[r][c] = 5
    result = validate_puzzle(empty_grid)
    assert not result.is_valid
    assert len(result.errors) == 1
    assert f"The number 5 appears 2 times in {place} " in result.errors[0]
    assert result.problem_cells == set(cells)


@pytest.mark.parametrize("value", [10, -1, 2.5, "5", "x", None, True])
def test_invalid_values_are_reported(empty_grid, value):
    empty_grid[3][6] = value
    result = validate_puzzle(empty_grid)
    assert not result.is_valid
    assert "row 4, column 7" in result.errors[0]
    assert result.problem_cells == {(3, 6)}


@pytest.mark.parametrize("grid", [
    None, [], "text", [[0] * 9] * 8, [[0] * 9] * 8 + [[0] * 8], [0] * 9,
])
def test_wrong_shape_is_reported(grid):
    result = validate_puzzle(grid)
    assert result.errors == ["The puzzle must have 9 rows with 9 cells each."]


def test_dead_end_is_reported(dead_end_grid):
    result = validate_puzzle(dead_end_grid)
    assert "no number fits at row 1, column 9" in result.errors[0]
    assert result.problem_cells == {(0, 8)}


def test_is_solved(solution, puzzle):
    assert is_solved(solution)
    assert not is_solved(puzzle)  # Correct so far, but incomplete
    solution[0][0] = 3            # Complete, but wrong
    assert not is_solved(solution)


def test_preserves_givens(puzzle, solution):
    assert preserves_givens(puzzle, solution)
    solution[0][0] = 9  # The puzzle gave a 5 here
    assert not preserves_givens(puzzle, solution)
