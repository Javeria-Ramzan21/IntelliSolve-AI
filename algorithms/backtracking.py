"""Solver 1: Basic Backtracking (uninformed search, our baseline).

It takes the next empty cell in reading order and tries 1 to 9. It uses no
information about which cell would be a smart choice.
"""

from algorithms.common import DEFAULT_TIME_LIMIT, run_search
from core.constraints import DIGITS, EMPTY, SIZE, is_valid_move

NAME = "Basic Backtracking"


def find_next_empty_cell(grid):
    """Return the first empty cell in reading order, or None if full."""
    for row in range(SIZE):
        for col in range(SIZE):
            if grid[row][col] == EMPTY:
                return row, col
    return None


def _search(grid, metrics):
    """Fill the grid. Return True if solved, or False at a dead end."""
    metrics.enter_node()

    cell = find_next_empty_cell(grid)
    if cell is None:
        return True  # Nothing left to fill: solved

    row, col = cell
    for number in DIGITS:
        if is_valid_move(grid, row, col, number):
            grid[row][col] = number       # Try this number
            if _search(grid, metrics):    # Solve the rest of the grid
                return True
            grid[row][col] = EMPTY        # It failed, so undo it
            metrics.backtracks += 1

    return False  # No number worked, so an earlier choice was wrong


def solve(puzzle, time_limit=DEFAULT_TIME_LIMIT):
    """Solve puzzle with Basic Backtracking and return a SolveResult."""
    return run_search(NAME, _search, puzzle, time_limit)
