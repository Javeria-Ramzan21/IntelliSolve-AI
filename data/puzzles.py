"""The six sample puzzles: two Easy, two Medium and two Hard.

The labels are not opinions. tests/test_puzzles.py checks that each puzzle has
exactly one solution and that its label matches evaluation/difficulty.py.

Sources, checked digit by digit on 31 December 2026:
- Wikipedia Example: first image in https://en.wikipedia.org/wiki/Sudoku
- Euler Grids 1, 2, 3, 6: https://projecteuler.net/problem=96 (sudoku.txt)
- Arto Inkala: https://www.sudokuwiki.org/Arto_Inkala_Sudoku
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Puzzle:
    """A named puzzle. rows holds nine strings of digits, where 0 is empty."""

    name: str
    difficulty: str
    rows: tuple

    @property
    def grid(self):
        """Return a new grid each time, so the stored puzzle never changes."""
        return [[int(digit) for digit in row] for row in self.rows]


PUZZLES = (
    Puzzle("Wikipedia Example", "Easy", (
        "530070000",
        "600195000",
        "098000060",
        "800060003",
        "400803001",
        "700020006",
        "060000280",
        "000419005",
        "000080079",
    )),
    Puzzle("Euler Grid 1", "Easy", (
        "003020600",
        "900305001",
        "001806400",
        "008102900",
        "700000008",
        "006708200",
        "002609500",
        "800203009",
        "005010300",
    )),
    Puzzle("Euler Grid 2", "Medium", (
        "200080300",
        "060070084",
        "030500209",
        "000105408",
        "000000000",
        "402706000",
        "301007040",
        "720040060",
        "004010003",
    )),
    Puzzle("Euler Grid 3", "Medium", (
        "000000907",
        "000420180",
        "000705026",
        "100904000",
        "050000040",
        "000507009",
        "920108000",
        "034059000",
        "507000000",
    )),
    Puzzle("Euler Grid 6", "Hard", (
        "100920000",
        "524010000",
        "000000070",
        "050008102",
        "000000000",
        "402700090",
        "060000000",
        "000030945",
        "000071006",
    )),
    Puzzle("Arto Inkala", "Hard", (
        "800000000",
        "003600000",
        "070090200",
        "050007000",
        "000045700",
        "000100030",
        "001000068",
        "008500010",
        "090000400",
    )),
)
