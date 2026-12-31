"""Setup shared by all three solvers, so they are measured in the same way.

There is no search strategy here. Each solver has its own search function.
"""

from core.metrics import (
    SearchLimitReached, SearchMetrics, SolveResult, SolveStatus,
)
from core.validator import validate_puzzle

DEFAULT_TIME_LIMIT = 30.0  # Seconds


def run_search(algorithm, search, puzzle, time_limit):
    """Run search(grid, metrics) on a copy of puzzle and return a SolveResult.

    The search must fill the grid and return True, or return False after
    trying every possibility. Invalid puzzles raise ValueError, because a
    solver never re-checks the given numbers and could return a wrong answer.
    """
    validation = validate_puzzle(puzzle)
    if not validation.is_valid:
        raise ValueError(" ".join(validation.errors))

    grid = [row[:] for row in puzzle]  # Never change the user's puzzle
    metrics = SearchMetrics(time_limit=time_limit)
    try:
        with metrics:
            solved = search(grid, metrics)
    except SearchLimitReached:
        return SolveResult(algorithm, SolveStatus.LIMIT_REACHED, metrics)

    if solved:
        return SolveResult(algorithm, SolveStatus.SOLVED, metrics, grid)
    return SolveResult(algorithm, SolveStatus.UNSOLVABLE, metrics)
