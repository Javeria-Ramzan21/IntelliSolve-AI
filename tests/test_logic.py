"""Tests for the logic engine: rules, explanations, hints and chaining."""

import copy
import random

import pytest

from algorithms.logic_engine import (
    NAKED_SINGLE, RULES, explain_deduction, find_blocker, find_hidden_singles,
    find_missing_places, find_naked_singles, get_cell_units, get_hint,
    solve_with_logic,
)
from core.candidates import get_all_candidates


def remove_numbers(solution, how_many, seed):
    """Empty some random cells. The same seed always gives the same grid."""
    grid = copy.deepcopy(solution)
    for position in random.Random(seed).sample(range(81), how_many):
        grid[position // 9][position % 9] = 0
    return grid


# --- Candidate elimination ---

def test_units_of_a_cell():
    names = [(unit.kind, unit.number) for unit in get_cell_units(4, 7)]
    assert names == [("row", 5), ("column", 8), ("box", 6)]


def test_blocker_names_the_rule_and_the_cell(puzzle):
    # Cell (0, 2): 7 is in its row, 8 in its column, 6 in its box.
    for number, kind, cell in [(7, "row", (0, 4)), (8, "column", (2, 2)),
                               (6, "box", (1, 0))]:
        unit, blocker = find_blocker(puzzle, 0, 2, number)
        assert (unit.kind, blocker) == (kind, cell)


def test_number_is_a_candidate_exactly_when_nothing_blocks_it(puzzle):
    for (r, c), options in get_all_candidates(puzzle).items():
        for number in range(1, 10):
            assert (number in options) == (find_blocker(puzzle, r, c, number) is None)


# --- Rules ---

def test_naked_single_is_found(puzzle):
    assert ("Naked Single", 4, 4, 5, None) in find_naked_singles(puzzle)


def test_hidden_single_is_found(hidden_single_grid):
    assert find_naked_singles(hidden_single_grid) == []
    (deduction,) = find_hidden_singles(hidden_single_grid)
    assert (deduction.row, deduction.col, deduction.number) == (0, 0, 5)


def test_empty_and_full_grids_give_no_deductions(empty_grid, solution):
    for grid in (empty_grid, solution):
        for rule in RULES:
            assert rule.find(grid) == []


@pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.name)
def test_every_deduction_is_correct(rule, solution):
    """The original grid is a solution, so any proved number must match it."""
    checked = 0
    for seed in range(30):
        grid = remove_numbers(solution, 50, seed)
        for deduction in rule.find(grid):
            assert solution[deduction.row][deduction.col] == deduction.number
            checked += 1
    assert checked > 0  # Make sure the test really tested something


# --- Explanations ---

def test_naked_single_explanation(puzzle):
    deduction = next(d for d in find_naked_singles(puzzle) if (d.row, d.col) == (4, 4))
    assert explain_deduction(puzzle, deduction) == [
        "If a cell has exactly one candidate, then it must contain that number.",
        "Row 5 contains: 1, 3, 4, 8.",
        "Column 5 contains: 1, 2, 6, 7, 8, 9.",
        "Box 5 contains: 2, 3, 6, 8.",
        "Together they rule out 1, 2, 3, 4, 6, 7, 8, 9.",
        "Only 5 is left for row 5, column 5.",
    ]


def test_hidden_single_explains_every_other_empty_cell(hidden_single_grid):
    (deduction,) = find_hidden_singles(hidden_single_grid)
    lines = explain_deduction(hidden_single_grid, deduction)
    assert len([line for line in lines if line.startswith("It cannot go")]) == 8
    assert ("It cannot go at row 1, column 2, because column 2 already has 5 "
            "at row 4, column 2.") in lines
    assert lines[-1] == "The only place left for 5 in row 1 is row 1, column 1."


# --- Hints ---

def test_hint_gives_a_correct_move_without_changing_the_grid(puzzle, solution):
    before = copy.deepcopy(puzzle)
    hint = get_hint(puzzle)
    row, col = hint.deduction.row, hint.deduction.col
    assert solution[row][col] == hint.deduction.number
    assert hint.candidates == {hint.deduction.number}
    assert hint.explanation
    assert puzzle == before


def test_hint_uses_hidden_single_when_there_is_no_naked_single(hidden_single_grid):
    hint = get_hint(hidden_single_grid)
    assert hint.message == "Place 5 at row 1, column 1 (Hidden Single)."
    assert len(hint.candidates) == 9


def test_following_hints_solves_the_puzzle(puzzle, solution):
    for _ in range(51):  # The puzzle has 51 empty cells
        move = get_hint(puzzle).deduction
        puzzle[move.row][move.col] = move.number
    assert puzzle == solution


@pytest.mark.parametrize("name, text", [
    ("hard_puzzle", "No direct logical move was found"),
    ("empty_grid", "No direct logical move was found"),
    ("solution", "already solved"),
    ("dead_end_grid", "no number fits at row 1, column 9"),
    ("unsolvable_puzzle", "This grid cannot be completed"),
])
def test_no_move_is_suggested_when_none_is_justified(request, name, text):
    hint = get_hint(request.getfixturevalue(name))
    assert hint.deduction is None
    assert text in hint.message


def test_hint_reports_duplicates(puzzle):
    puzzle[0][2] = 5
    hint = get_hint(puzzle)
    assert hint.deduction is None
    assert "appears 2 times in row 1" in hint.message


def test_missing_places(puzzle):
    assert find_missing_places(puzzle) == []
    puzzle[0][2] = 1  # Allowed by the rules, but wrong (the answer is 4)
    assert find_missing_places(puzzle)


# --- Forward chaining ---

def test_logic_solves_the_example(puzzle, solution):
    before = copy.deepcopy(puzzle)
    result = solve_with_logic(puzzle)
    assert result.is_complete
    assert result.grid == solution
    assert len(result.steps) == 51
    assert puzzle == before


def test_logic_stops_instead_of_guessing(hard_puzzle):
    result = solve_with_logic(hard_puzzle)
    assert not result.is_complete
    assert result.steps == []
    assert result.grid == hard_puzzle


def test_rules_can_be_limited(hidden_single_grid):
    assert solve_with_logic(hidden_single_grid, rules=(NAKED_SINGLE,)).steps == []
    assert solve_with_logic(hidden_single_grid).steps[0].rule == "Hidden Single"


def test_invalid_puzzle_is_rejected(puzzle):
    puzzle[0][2] = 5
    with pytest.raises(ValueError, match="appears 2 times"):
        solve_with_logic(puzzle)
