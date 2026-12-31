"""Sudoku rules (the CONSTRAINTS of our Constraint Satisfaction Problem).

A grid is a list of 9 rows, and each row is a list of 9 whole numbers.
The number 0 means "empty". Rows and columns are counted from 0 in the code.
"""

from typing import NamedTuple

SIZE = 9
BOX_SIZE = 3
EMPTY = 0
DIGITS = range(1, SIZE + 1)  # 1, 2, ..., 9


class Unit(NamedTuple):
    """Nine cells that must all contain different numbers."""

    kind: str     # "row", "column" or "box"
    number: int   # 1 to 9, as shown to the user
    cells: tuple  # Nine (row, col) positions


class Conflict(NamedTuple):
    """A number that appears more than once in one unit."""

    kind: str
    number: int   # Which row, column or box (1 to 9)
    value: int    # The repeated Sudoku number
    cells: tuple  # Every position where it appears


def describe_cell(cell):
    """Turn a position such as (0, 4) into 'row 1, column 5'."""
    row, col = cell
    return f"row {row + 1}, column {col + 1}"


def get_box_start(row, col):
    """Return the top-left cell of the 3x3 box containing (row, col).

    Example: row 4 is in the middle band, because 4 // 3 = 1 and 1 * 3 = 3.
    """
    return (row // BOX_SIZE) * BOX_SIZE, (col // BOX_SIZE) * BOX_SIZE


def is_valid_move(grid, row, col, number):
    """Return True if number can go in (row, col) without breaking a rule.

    The cell itself is skipped, so a number never conflicts with itself.
    """
    for i in range(SIZE):
        if i != col and grid[row][i] == number:  # Row rule
            return False
        if i != row and grid[i][col] == number:  # Column rule
            return False

    box_row, box_col = get_box_start(row, col)   # Box rule
    for r in range(box_row, box_row + BOX_SIZE):
        for c in range(box_col, box_col + BOX_SIZE):
            if (r, c) != (row, col) and grid[r][c] == number:
                return False

    return True


def _build_units():
    """List all 27 units: 9 rows, 9 columns and 9 boxes."""
    units = []
    for i in range(SIZE):
        units.append(Unit("row", i + 1, tuple((i, c) for c in range(SIZE))))
    for i in range(SIZE):
        units.append(Unit("column", i + 1, tuple((r, i) for r in range(SIZE))))
    for i in range(SIZE):
        # Boxes are numbered 1 to 9, left to right and then top to bottom.
        top = (i // BOX_SIZE) * BOX_SIZE
        left = (i % BOX_SIZE) * BOX_SIZE
        cells = tuple(
            (r, c)
            for r in range(top, top + BOX_SIZE)
            for c in range(left, left + BOX_SIZE)
        )
        units.append(Unit("box", i + 1, cells))
    return tuple(units)


UNITS = _build_units()


def get_peers(row, col):
    """Return the 20 other cells that share a row, column or box with a cell."""
    peers = set()
    for unit in UNITS:
        if (row, col) in unit.cells:
            peers.update(unit.cells)
    peers.discard((row, col))
    return peers


def find_conflicts(grid):
    """Return a Conflict for every number repeated in a row, column or box."""
    conflicts = []
    for unit in UNITS:
        for value in DIGITS:
            cells = tuple((r, c) for r, c in unit.cells if grid[r][c] == value)
            if len(cells) > 1:
                conflicts.append(Conflict(unit.kind, unit.number, value, cells))
    return conflicts
