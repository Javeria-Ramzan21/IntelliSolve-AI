"""Example grids shared by the tests. Pytest loads this file automatically.

A test receives a grid by naming it as a parameter. Each test gets a fresh
copy, so changing it cannot affect other tests.
"""

import pytest


def make_grid(text):
    """Turn nine lines of digits into a grid. 0 means empty."""
    return [[int(digit) for digit in line] for line in text.split()]


@pytest.fixture
def puzzle():
    """The example puzzle from Wikipedia's Sudoku article."""
    return make_grid("""
        530070000
        600195000
        098000060
        800060003
        400803001
        700020006
        060000280
        000419005
        000080079
    """)


@pytest.fixture
def solution():
    """The published solution of the puzzle above."""
    return make_grid("""
        534678912
        672195348
        198342567
        859761423
        426853791
        713924856
        961537284
        287419635
        345286179
    """)


@pytest.fixture
def empty_grid():
    return [[0] * 9 for _ in range(9)]


@pytest.fixture
def dead_end_grid(empty_grid):
    """No duplicates, but nothing fits in the top-right cell.

    Its row already has 1 to 8, and its column already has 9.
    """
    empty_grid[0] = [1, 2, 3, 4, 5, 6, 7, 8, 0]
    empty_grid[5][8] = 9
    return empty_grid


@pytest.fixture
def hard_puzzle():
    """A widely published hard puzzle by Arto Inkala, with 21 given numbers."""
    return make_grid("""
        800000000
        003600000
        070090200
        050007000
        000045700
        000100030
        001000068
        008500010
        090000400
    """)


@pytest.fixture
def unsolvable_puzzle(puzzle):
    """Passes validation, but has no solution.

    The correct number at (0, 2) is 4. Here we give 1 instead, which breaks
    no rule yet. The example puzzle has only one solution, so none remains.
    """
    puzzle[0][2] = 1
    return puzzle


@pytest.fixture
def slow_puzzle():
    """A 17-clue puzzle known for being very slow for Basic Backtracking."""
    return make_grid("""
        000000000
        000003085
        001020000
        000507000
        004000100
        090000000
        500000073
        002010000
        000040009
    """)


@pytest.fixture
def hidden_single_grid(empty_grid):
    """Four 5s that leave only (0, 0) for a 5 in row 1.

    That cell still has nine candidates, so it is not a Naked Single.
    """
    for row, col in [(1, 3), (2, 6), (3, 1), (6, 2)]:
        empty_grid[row][col] = 5
    return empty_grid
