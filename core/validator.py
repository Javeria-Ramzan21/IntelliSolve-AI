"""Checks a whole puzzle and explains any problems in plain English."""

from dataclasses import dataclass, field

from core.candidates import find_cells_without_candidates
from core.constraints import EMPTY, SIZE, describe_cell, find_conflicts


@dataclass
class ValidationResult:
    """The outcome of checking a puzzle."""

    errors: list = field(default_factory=list)       # Messages for the user
    problem_cells: set = field(default_factory=set)  # Cells to highlight

    @property
    def is_valid(self):
        return not self.errors


def _has_correct_shape(grid):
    """Return True if grid is a list of 9 lists with 9 items each."""
    return (
        isinstance(grid, list)
        and len(grid) == SIZE
        and all(isinstance(row, list) and len(row) == SIZE for row in grid)
    )


def _is_allowed_value(value):
    """Return True for whole numbers from 0 (empty) to 9."""
    # Python treats True as the number 1, so True and False are ruled out first.
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    return EMPTY <= value <= SIZE


def validate_puzzle(grid):
    """Check the shape, values, duplicates and dead-end cells, in that order.

    Each check needs the earlier ones to pass, so we stop at the first kind of
    problem but report every example of it.

    A valid result does NOT prove that the puzzle has a solution. Some
    unsolvable puzzles pass these checks and are only found by searching.
    """
    result = ValidationResult()

    if not _has_correct_shape(grid):
        result.errors.append("The puzzle must have 9 rows with 9 cells each.")
        return result

    for r in range(SIZE):
        for c in range(SIZE):
            if not _is_allowed_value(grid[r][c]):
                result.errors.append(
                    f"Invalid value {grid[r][c]!r} at {describe_cell((r, c))}. "
                    "Use a whole number from 1 to 9, or leave the cell empty."
                )
                result.problem_cells.add((r, c))
    if result.errors:
        return result

    for conflict in find_conflicts(grid):
        places = "; ".join(describe_cell(cell) for cell in conflict.cells)
        result.errors.append(
            f"The number {conflict.value} appears {len(conflict.cells)} times "
            f"in {conflict.kind} {conflict.number} ({places})."
        )
        result.problem_cells.update(conflict.cells)
    if result.errors:
        return result

    for cell in find_cells_without_candidates(grid):
        result.errors.append(
            f"This puzzle cannot be solved: no number fits at {describe_cell(cell)}."
        )
        result.problem_cells.add(cell)
    return result


def is_solved(grid):
    """Return True if the grid is completely filled and breaks no rules."""
    return validate_puzzle(grid).is_valid and all(EMPTY not in row for row in grid)


def preserves_givens(puzzle, solution):
    """Return True if every number given in puzzle is unchanged in solution."""
    return all(
        puzzle[r][c] in (EMPTY, solution[r][c])
        for r in range(SIZE)
        for c in range(SIZE)
    )
