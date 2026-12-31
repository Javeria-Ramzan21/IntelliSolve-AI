"""Tests for the parts special to MRV Backtracking."""

from algorithms import backtracking, mrv_solver
from algorithms.mrv_solver import select_most_constrained_cell


def test_selects_cell_with_fewest_candidates(empty_grid):
    empty_grid[7] = [1, 2, 3, 4, 5, 6, 7, 0, 0]  # Only 8 and 9 are left
    assert select_most_constrained_cell(empty_grid) == ((7, 7), {8, 9})


def test_tie_goes_to_first_cell(empty_grid):
    assert select_most_constrained_cell(empty_grid)[0] == (0, 0)


def test_dead_end_is_selected(dead_end_grid):
    assert select_most_constrained_cell(dead_end_grid) == ((0, 8), set())


def test_full_grid_has_no_cell_to_select(solution):
    assert select_most_constrained_cell(solution) is None


def test_explores_fewer_nodes_than_baseline_on_example(puzzle):
    # True for this puzzle. It is not guaranteed for every puzzle.
    mrv = mrv_solver.solve(puzzle).metrics
    basic = backtracking.solve(puzzle).metrics
    assert mrv.nodes < basic.nodes
