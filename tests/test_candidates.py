"""Tests for candidate generation."""

import pytest

from core.candidates import (
    find_cells_without_candidates, get_all_candidates, get_candidates,
    get_empty_cells,
)
from core.constraints import is_valid_move


def test_candidates_worked_out_by_hand(puzzle):
    # Cell (0, 2): row has 5, 3, 7; column has 8; box has 5, 3, 6, 9, 8.
    assert get_candidates(puzzle, 0, 2) == {1, 2, 4}


def test_single_candidate(puzzle):
    # The centre cell can only be 5.
    assert get_candidates(puzzle, 4, 4) == {5}


def test_empty_grid_allows_every_number(empty_grid):
    everything = get_all_candidates(empty_grid)
    assert len(everything) == 81
    assert all(options == set(range(1, 10)) for options in everything.values())


def test_filled_cell_raises_error(puzzle):
    with pytest.raises(ValueError, match="already filled"):
        get_candidates(puzzle, 0, 0)


def test_empty_cells(puzzle, solution):
    cells = get_empty_cells(puzzle)
    assert len(cells) == 51  # 81 cells - 30 given numbers
    assert cells[0] == (0, 2)
    assert get_empty_cells(solution) == []


def test_correct_answer_is_always_a_candidate(puzzle, solution):
    for (r, c), options in get_all_candidates(puzzle).items():
        assert solution[r][c] in options


def test_candidates_agree_with_is_valid_move(puzzle, hard_puzzle, dead_end_grid):
    for grid in (puzzle, hard_puzzle, dead_end_grid):
        for (r, c), options in get_all_candidates(grid).items():
            assert options == {n for n in range(1, 10) if is_valid_move(grid, r, c, n)}


def test_dead_end_cell_is_found(dead_end_grid, puzzle):
    assert find_cells_without_candidates(dead_end_grid) == [(0, 8)]
    assert find_cells_without_candidates(puzzle) == []


def test_grid_is_not_changed(puzzle):
    before = [row[:] for row in puzzle]
    get_all_candidates(puzzle)
    assert puzzle == before
