"""Logic engine: fills cells by proof instead of by guessing.

Knowledge is stored as explicit IF-THEN rules (see RULES below). Inference
means applying a rule to the current grid to deduce a number. Repeating this
until no rule applies is called forward chaining.

Every deduction assumes that the numbers already on the grid are correct.
"""

from dataclasses import dataclass, field
from typing import Callable, NamedTuple

from core.candidates import get_all_candidates, get_candidates
from core.constraints import DIGITS, EMPTY, UNITS, Unit, describe_cell
from core.metrics import SearchMetrics
from core.validator import is_solved, validate_puzzle


class Deduction(NamedTuple):
    """A number that a rule has proved for one cell."""

    rule: str
    row: int
    col: int
    number: int
    unit: Unit | None = None  # Where a Hidden Single was found


class Rule(NamedTuple):
    """One piece of knowledge: its name, its meaning and how to apply it."""

    name: str
    statement: str
    find: Callable  # Takes a grid and returns a list of Deductions


# --- Candidate elimination -------------------------------------------------

def get_cell_units(row, col):
    """Return the row, column and box that contain a cell, in that order."""
    return [unit for unit in UNITS if (row, col) in unit.cells]


def get_unit_numbers(grid, unit):
    """Return the numbers already placed in a unit, in increasing order."""
    return sorted(grid[r][c] for r, c in unit.cells if grid[r][c] != EMPTY)


def find_blocker(grid, row, col, number):
    """Return (unit, cell) showing why number cannot go in (row, col).

    "cell" already holds the number and shares "unit" with (row, col).
    Returns None if nothing blocks it, so the number is still a candidate.
    """
    for unit in get_cell_units(row, col):
        for r, c in unit.cells:
            if (r, c) != (row, col) and grid[r][c] == number:
                return unit, (r, c)
    return None


# --- Inference rules -------------------------------------------------------

def find_naked_singles(grid):
    """Find the empty cells that have exactly one candidate."""
    return [
        Deduction("Naked Single", row, col, min(options))
        for (row, col), options in get_all_candidates(grid).items()
        if len(options) == 1
    ]


def _find_places(candidates, unit, number):
    """Return the empty cells of a unit where number could still go."""
    return [cell for cell in unit.cells if number in candidates.get(cell, ())]


def find_hidden_singles(grid):
    """Find numbers that have only one possible place in a row, column or box.

    The same cell can be found through several units; the first one is kept.
    """
    candidates = get_all_candidates(grid)
    found = {}
    for unit in UNITS:
        for number in DIGITS:
            places = _find_places(candidates, unit, number)
            if len(places) == 1:
                row, col = places[0]
                found.setdefault(
                    (row, col, number),
                    Deduction("Hidden Single", row, col, number, unit),
                )
    return list(found.values())


NAKED_SINGLE = Rule(
    "Naked Single",
    "If a cell has exactly one candidate, then it must contain that number.",
    find_naked_singles,
)
HIDDEN_SINGLE = Rule(
    "Hidden Single",
    "If a number has only one possible place in a row, column or box, "
    "then it must go there.",
    find_hidden_singles,
)

# The knowledge base. Simpler rules come first, so hints stay easy to follow.
RULES = (NAKED_SINGLE, HIDDEN_SINGLE)


def find_missing_places(grid):
    """Return (unit, number) for each number that no longer fits in a unit.

    Any result proves that the grid cannot be completed. The validator does
    not check this, because it looks at cells, not at missing numbers.
    """
    candidates = get_all_candidates(grid)
    return [
        (unit, number)
        for unit in UNITS
        for number in DIGITS
        if number not in get_unit_numbers(grid, unit)
        and not _find_places(candidates, unit, number)
    ]


# --- Explanations ----------------------------------------------------------

def _join(numbers):
    return ", ".join(str(number) for number in numbers)


def explain_deduction(grid, deduction):
    """Return sentences proving a deduction, using the numbers on the grid.

    grid must be the grid before the deduced number is placed.
    """
    row, col, number = deduction.row, deduction.col, deduction.number
    place = describe_cell((row, col))

    if deduction.rule == NAKED_SINGLE.name:
        lines = [NAKED_SINGLE.statement]
        for unit in get_cell_units(row, col):
            numbers = _join(get_unit_numbers(grid, unit)) or "no numbers yet"
            lines.append(f"{unit.kind.capitalize()} {unit.number} contains: {numbers}.")
        ruled_out = _join(n for n in DIGITS if find_blocker(grid, row, col, n))
        lines.append(f"Together they rule out {ruled_out}.")
        lines.append(f"Only {number} is left for {place}.")
        return lines

    unit = deduction.unit
    unit_name = f"{unit.kind} {unit.number}"
    lines = [
        HIDDEN_SINGLE.statement,
        f"{unit_name.capitalize()} still needs the number {number}.",
    ]
    for cell in unit.cells:
        if cell != (row, col) and grid[cell[0]][cell[1]] == EMPTY:
            blocking_unit, blocker = find_blocker(grid, *cell, number)
            lines.append(
                f"It cannot go at {describe_cell(cell)}, because {blocking_unit.kind} "
                f"{blocking_unit.number} already has {number} at {describe_cell(blocker)}."
            )
    lines.append(f"The only place left for {number} in {unit_name} is {place}.")
    return lines


# --- Hints -----------------------------------------------------------------

@dataclass
class Hint:
    """The answer to "what should I do next?"."""

    message: str
    deduction: Deduction | None = None  # None when no move is suggested
    candidates: set = field(default_factory=set)
    explanation: list = field(default_factory=list)


def get_hint(grid):
    """Suggest one provable move, or explain why there is none."""
    validation = validate_puzzle(grid)
    if not validation.is_valid:
        return Hint("Fix this first: " + " ".join(validation.errors))
    if is_solved(grid):
        return Hint("The puzzle is already solved.")

    missing = find_missing_places(grid)
    if missing:
        unit, number = missing[0]
        return Hint(
            f"This grid cannot be completed: {number} has no possible place in "
            f"{unit.kind} {unit.number}. An earlier number must be wrong."
        )

    for rule in RULES:
        deductions = rule.find(grid)
        if deductions:
            best = deductions[0]
            return Hint(
                f"Place {best.number} at {describe_cell((best.row, best.col))} "
                f"({best.rule}).",
                best,
                get_candidates(grid, best.row, best.col),
                explain_deduction(grid, best),
            )

    return Hint(
        "No direct logical move was found. This hint system knows Naked Singles "
        "and Hidden Singles, and neither applies here. The puzzle may need a more "
        "advanced technique or a search algorithm."
    )


# --- Forward chaining ------------------------------------------------------

@dataclass
class LogicResult:
    """How far logic alone could get."""

    grid: list   # The grid with every deduced number filled in
    steps: list  # The Deductions, in the order they were made
    is_complete: bool
    elapsed_seconds: float = 0.0  # Time spent applying the rules


def solve_with_logic(puzzle, rules=RULES):
    """Apply the rules again and again until none of them gives a new number.

    It never guesses, so it may stop before the puzzle is finished.
    """
    validation = validate_puzzle(puzzle)
    if not validation.is_valid:
        raise ValueError(" ".join(validation.errors))

    grid = [row[:] for row in puzzle]
    steps = []
    with SearchMetrics() as metrics:  # Used only as a stopwatch here
        while True:
            # Take the first deduction from the simplest rule that gives one.
            step = next((d for rule in rules for d in rule.find(grid)), None)
            if step is None:
                break
            grid[step.row][step.col] = step.number
            steps.append(step)
    return LogicResult(grid, steps, is_solved(grid), metrics.elapsed_seconds)
