"""Tests for the row, column and box rules."""

import pytest

from core.constraints import (
    UNITS, find_conflicts, get_box_start, get_peers, is_valid_move,
)


@pytest.mark.parametrize("cell, expected", [
    ((0, 0), (0, 0)), ((2, 2), (0, 0)), ((4, 4), (3, 3)),
    ((0, 8), (0, 6)), ((8, 0), (6, 0)), ((8, 8), (6, 6)),
])
def test_box_start(cell, expected):
    assert get_box_start(*cell) == expected


# A 5 is placed at (4, 4). Each cell below shares exactly one unit with it.
@pytest.mark.parametrize("cell", [(4, 0), (0, 4), (3, 3)],
                         ids=["same row", "same column", "same box"])
def test_move_breaking_one_rule_is_rejected(empty_grid, cell):
    empty_grid[4][4] = 5
    assert not is_valid_move(empty_grid, *cell, 5)
    assert is_valid_move(empty_grid, *cell, 6)


def test_unrelated_cell_is_allowed(empty_grid):
    empty_grid[4][4] = 5
    assert is_valid_move(empty_grid, 0, 0, 5)


def test_number_does_not_conflict_with_itself(solution):
    assert all(
        is_valid_move(solution, r, c, solution[r][c])
        for r in range(9) for c in range(9)
    )


def test_units_cover_every_cell_three_times():
    assert len(UNITS) == 27
    all_cells = [cell for unit in UNITS for cell in unit.cells]
    for r in range(9):
        for c in range(9):
            assert all_cells.count((r, c)) == 3


def test_peers():
    peers = get_peers(4, 4)
    assert len(peers) == 20
    assert {(4, 0), (0, 4), (3, 3)} <= peers
    assert (4, 4) not in peers
    assert (0, 0) not in peers


def test_no_conflicts_in_correct_grids(puzzle, solution, empty_grid):
    for grid in (puzzle, solution, empty_grid):
        assert find_conflicts(grid) == []


@pytest.mark.parametrize("cells, kind, number", [
    (((2, 0), (2, 8)), "row", 3),
    (((0, 7), (8, 7)), "column", 8),
    (((3, 6), (5, 8)), "box", 6),
])
def test_conflict_is_located(empty_grid, cells, kind, number):
    for r, c in cells:
        empty_grid[r][c] = 7
    assert find_conflicts(empty_grid) == [(kind, number, 7, cells)]


def test_one_duplicate_can_break_two_rules(empty_grid):
    empty_grid[0][0] = empty_grid[0][1] = 4  # Same row and same box
    assert [c.kind for c in find_conflicts(empty_grid)] == ["row", "box"]
