"""Solver 2: Backtracking with Minimum Remaining Values (MRV).

MRV is a heuristic (a rule of thumb) for choosing the next cell: take the one
with the fewest candidates. With 2 candidates the first guess is right half
the time; with 6 it usually is not. Mistakes are also found sooner.
"""

from algorithms.common import DEFAULT_TIME_LIMIT, run_search
from core.candidates import get_candidates, get_empty_cells
from core.constraints import EMPTY

NAME = "MRV Backtracking"


def select_most_constrained_cell(grid):
    """Return (cell, candidates) for the empty cell with the fewest candidates.

    Ties go to the first cell in reading order. Returns None if the grid is
    full. Candidates are worked out again on every call: simple, but slow.
    """
    best = None
    for cell in get_empty_cells(grid):
        candidates = get_candidates(grid, *cell)
        if best is None or len(candidates) < len(best[1]):
            best = (cell, candidates)
        if not candidates:
            break  # A dead end: no cell can have fewer than 0
    return best


def _search(grid, metrics):
    """Fill the grid. Return True if solved, or False at a dead end."""
    metrics.enter_node()

    choice = select_most_constrained_cell(grid)
    if choice is None:
        return True  # Nothing left to fill: solved

    (row, col), candidates = choice
    for number in sorted(candidates):  # Empty at a dead end: no attempts
        grid[row][col] = number
        if _search(grid, metrics):
            return True
        grid[row][col] = EMPTY
        metrics.backtracks += 1

    return False


def solve(puzzle, time_limit=DEFAULT_TIME_LIMIT):
    """Solve puzzle with MRV Backtracking and return a SolveResult."""
    return run_search(NAME, _search, puzzle, time_limit)
