"""Solver 3: MRV with Forward Checking.

This solver remembers the domain (candidate set) of every empty cell. After
placing a number, it removes that number from the cell's peers. If a peer has
nothing left (a "domain wipeout"), the move is undone at once, without
entering another search state.
"""

from algorithms.common import DEFAULT_TIME_LIMIT, run_search
from core.candidates import get_all_candidates
from core.constraints import EMPTY, SIZE, get_peers

NAME = "MRV + Forward Checking"

# Worked out once, because the search needs these lists thousands of times.
PEERS = {(r, c): get_peers(r, c) for r in range(SIZE) for c in range(SIZE)}


def forward_check(domains, cell, number):
    """Remove number from the domains of cell's empty peers.

    Returns (changed, ok). "changed" lists the peers that lost the number, so
    the move can be undone. "ok" is False if a peer has no candidates left.
    """
    changed = []
    for peer in PEERS[cell]:
        if peer in domains and number in domains[peer]:
            domains[peer].remove(number)
            changed.append(peer)
            if not domains[peer]:
                return changed, False  # Domain wipeout
    return changed, True


def restore_domains(domains, changed, number):
    """Undo forward_check by giving the number back to the changed peers."""
    for peer in changed:
        domains[peer].add(number)


def _search_with_domains(grid, domains, metrics):
    """Fill the grid. domains holds the candidates of every empty cell."""
    metrics.enter_node()

    if not domains:
        return True  # Nothing left to fill: solved

    # MRV: fewest candidates first. Ties go to the first in reading order.
    cell = min(domains, key=lambda position: (len(domains[position]), position))
    row, col = cell
    candidates = domains.pop(cell)  # This cell is no longer empty

    for number in sorted(candidates):
        grid[row][col] = number
        changed, ok = forward_check(domains, cell, number)
        if ok and _search_with_domains(grid, domains, metrics):
            return True
        restore_domains(domains, changed, number)
        grid[row][col] = EMPTY
        metrics.backtracks += 1

    domains[cell] = candidates  # The cell is empty again
    return False


def _search(grid, metrics):
    """Build the starting domains, then search. Both parts are timed."""
    return _search_with_domains(grid, get_all_candidates(grid), metrics)


def solve(puzzle, time_limit=DEFAULT_TIME_LIMIT):
    """Solve puzzle with MRV + Forward Checking and return a SolveResult."""
    return run_search(NAME, _search, puzzle, time_limit)
