"""Tests for the sample puzzles, the solution counter and difficulty labels."""

from collections import Counter

import pytest

from algorithms import forward_checking
from algorithms.solution_counter import count_solutions, require_unique_solution
from core.metrics import SearchLimitReached
from core.validator import is_solved, validate_puzzle
from data.puzzles import PUZZLES
from evaluation.difficulty import classify_difficulty

each_puzzle = pytest.mark.parametrize("sample", PUZZLES, ids=lambda p: p.name)


# --- Puzzle library ---

def test_library_has_two_puzzles_of_each_difficulty():
    assert Counter(p.difficulty for p in PUZZLES) == {"Easy": 2, "Medium": 2, "Hard": 2}
    assert len({p.name for p in PUZZLES}) == 6
    assert len({p.rows for p in PUZZLES}) == 6


@each_puzzle
def test_puzzle_is_valid(sample):
    assert validate_puzzle(sample.grid).errors == []


@each_puzzle
def test_puzzle_has_exactly_one_solution(sample):
    assert count_solutions(sample.grid) == 1
    require_unique_solution(sample.grid)  # Must not raise an error


@each_puzzle
def test_label_matches_the_criteria(sample):
    assert classify_difficulty(sample.grid).label == sample.difficulty


def test_changing_a_grid_does_not_change_the_library():
    PUZZLES[0].grid[0][0] = 9
    assert PUZZLES[0].grid[0][0] == 5


# --- Solution counter ---

def test_counts_zero_one_and_several(unsolvable_puzzle, solution, empty_grid):
    assert count_solutions(unsolvable_puzzle) == 0
    assert count_solutions(solution) == 1  # Already complete
    assert count_solutions(empty_grid) == 2  # Two or more: stops counting at 2


def test_counts_a_puzzle_with_exactly_two_solutions(solution):
    # Rows 1 and 4 have 6 7 and 7 6 in columns 4 and 5. Once these four cells
    # are empty, the 6s and 7s can be swapped without breaking any rule.
    for row, col in [(0, 3), (0, 4), (3, 3), (3, 4)]:
        solution[row][col] = 0
    assert count_solutions(solution, limit=10) == 2


def test_counter_does_not_change_the_puzzle(puzzle):
    before = [row[:] for row in puzzle]
    count_solutions(puzzle)
    assert puzzle == before


def test_counter_never_guesses_when_time_runs_out(puzzle):
    with pytest.raises(SearchLimitReached):
        count_solutions(puzzle, time_limit=0)


@pytest.mark.parametrize("name, message", [
    ("unsolvable_puzzle", "no solution"),
    ("empty_grid", "more than one solution"),
    ("dead_end_grid", "no number fits"),
])
def test_unsuitable_puzzles_are_rejected(request, name, message):
    grid = request.getfixturevalue(name)
    for check in (require_unique_solution, classify_difficulty):
        with pytest.raises(ValueError, match=message):
            check(grid)


def test_duplicates_are_rejected(puzzle):
    puzzle[0][2] = 5
    assert count_solutions(puzzle) == 0
    with pytest.raises(ValueError, match="appears 2 times"):
        require_unique_solution(puzzle)


# --- Difficulty ---

@each_puzzle
def test_measurements_support_the_label(sample):
    report = classify_difficulty(sample.grid)
    deductions = report.naked_singles + report.hidden_singles
    if report.label == "Easy":
        assert report.hidden_singles == 0
    if report.label == "Medium":
        assert report.hidden_singles > 0
    # Logic fills every empty cell, except in Hard puzzles.
    assert (deductions == report.empty_cells) == (report.label != "Hard")


def test_label_does_not_depend_on_the_number_of_empty_cells():
    # This Easy puzzle has as many empty cells as this Medium one.
    easy, medium = PUZZLES[0], PUZZLES[2]
    assert classify_difficulty(easy.grid).empty_cells == 51
    assert classify_difficulty(medium.grid).empty_cells == 51


def test_solutions_are_correct():
    for sample in PUZZLES:
        assert is_solved(forward_checking.solve(sample.grid).solution)
