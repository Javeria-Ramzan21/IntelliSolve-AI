"""Checks whether a puzzle has zero, one or several solutions.

This is backtracking with Forward Checking, but it does not stop at the first
solution. Finding a second one is enough to know that a puzzle is not unique,
so the search stops there instead of listing them all.
"""

from algorithms.common import DEFAULT_TIME_LIMIT
from algorithms.forward_checking import forward_check, restore_domains
from core.candidates import get_all_candidates
from core.metrics import SearchMetrics
from core.validator import validate_puzzle


def _count(domains, limit, metrics):
    """Return the number of ways to fill the remaining cells, up to limit."""
    metrics.enter_node()
    if not domains:
        return 1  # Every cell is filled: one solution found

    cell = min(domains, key=lambda position: (len(domains[position]), position))
    candidates = domains.pop(cell)
    found = 0
    for number in sorted(candidates):
        changed, ok = forward_check(domains, cell, number)
        if ok:
            found += _count(domains, limit - found, metrics)
        restore_domains(domains, changed, number)
        if found >= limit:
            break
    domains[cell] = candidates
    return found


def count_solutions(puzzle, limit=2, time_limit=DEFAULT_TIME_LIMIT):
    """Return the number of solutions, stopping at limit.

    With the default limit, 2 means "two or more". Invalid puzzles have 0.
    Raises SearchLimitReached if time runs out, because any number returned
    then would be a guess.
    """
    if not validate_puzzle(puzzle).is_valid:
        return 0
    with SearchMetrics(time_limit=time_limit) as metrics:
        return _count(get_all_candidates(puzzle), limit, metrics)


def require_unique_solution(puzzle):
    """Raise ValueError unless puzzle is valid and has exactly one solution."""
    validation = validate_puzzle(puzzle)
    if not validation.is_valid:
        raise ValueError(" ".join(validation.errors))
    solutions = count_solutions(puzzle)
    if solutions == 0:
        raise ValueError("The puzzle has no solution.")
    if solutions > 1:
        raise ValueError("The puzzle has more than one solution.")
