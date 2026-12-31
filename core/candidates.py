"""Candidate numbers (the DOMAINS of our Constraint Satisfaction Problem).

The VARIABLES are the empty cells. The domain of each one is the set of
numbers that can go there without breaking a rule right now.
"""

from core.constraints import BOX_SIZE, DIGITS, EMPTY, SIZE, get_box_start


def get_empty_cells(grid):
    """Return the position of every empty cell, in reading order."""
    return [
        (row, col)
        for row in range(SIZE)
        for col in range(SIZE)
        if grid[row][col] == EMPTY
    ]


def get_candidates(grid, row, col):
    """Return the set of numbers allowed in one empty cell.

    An empty set means a dead end: no number fits. A filled cell is not a
    variable, so asking for its candidates is a mistake and raises an error.

    We collect the used numbers once and remove them from 1 to 9. This gives
    the same answer as calling is_valid_move nine times, but much faster.
    """
    if grid[row][col] != EMPTY:
        raise ValueError(f"Cell ({row}, {col}) is already filled.")

    box_row, box_col = get_box_start(row, col)
    used = set(grid[row])                            # Row
    used.update(grid[r][col] for r in range(SIZE))   # Column
    for r in range(box_row, box_row + BOX_SIZE):     # Box
        used.update(grid[r][box_col:box_col + BOX_SIZE])
    return set(DIGITS) - used


def get_all_candidates(grid):
    """Return {(row, col): candidates} for every empty cell."""
    return {(r, c): get_candidates(grid, r, c) for r, c in get_empty_cells(grid)}


def find_cells_without_candidates(grid):
    """Return the empty cells where no number fits."""
    return [cell for cell, options in get_all_candidates(grid).items() if not options]
