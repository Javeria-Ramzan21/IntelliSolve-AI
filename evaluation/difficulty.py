"""Labels a puzzle Easy, Medium or Hard by measuring what it takes to solve it.

Easy:   Naked Singles alone solve it.
Medium: Naked Singles are not enough, but adding Hidden Singles solves it.
Hard:   Both rules together get stuck, so it needs search.

The label depends only on these rules. The number of deductions and the search
effort are reported as supporting evidence.
"""

from dataclasses import dataclass

from algorithms import forward_checking
from algorithms.logic_engine import HIDDEN_SINGLE, NAKED_SINGLE, solve_with_logic
from algorithms.solution_counter import require_unique_solution
from core.candidates import get_empty_cells


@dataclass
class DifficultyReport:
    """A difficulty label and the measurements behind it."""

    label: str
    reason: str
    empty_cells: int
    naked_singles: int      # Deductions made with each rule
    hidden_singles: int
    search_nodes: int       # Effort of MRV + Forward Checking
    search_backtracks: int


def classify_difficulty(puzzle):
    """Measure a puzzle and return a DifficultyReport.

    Raises ValueError unless the puzzle has exactly one solution.
    """
    require_unique_solution(puzzle)

    logic = solve_with_logic(puzzle)
    empty_cells = len(get_empty_cells(puzzle))
    naked = sum(step.rule == NAKED_SINGLE.name for step in logic.steps)
    hidden = sum(step.rule == HIDDEN_SINGLE.name for step in logic.steps)

    if solve_with_logic(puzzle, rules=(NAKED_SINGLE,)).is_complete:
        label, reason = "Easy", "Naked Singles alone solve it."
    elif logic.is_complete:
        label = "Medium"
        reason = f"Solving it by logic also took {hidden} Hidden Singles."
    else:
        label = "Hard"
        reason = (
            f"Logic filled only {len(logic.steps)} of {empty_cells} empty cells, "
            "so it needs search."
        )

    search = forward_checking.solve(puzzle).metrics
    return DifficultyReport(
        label, reason, empty_cells, naked, hidden, search.nodes, search.backtracks
    )
