"""Tests for the parts special to Forward Checking."""

import copy

import pytest

from algorithms import forward_checking, mrv_solver
from algorithms.forward_checking import forward_check, restore_domains
from core.candidates import get_all_candidates


def test_number_is_removed_from_peers_only(empty_grid):
    domains = get_all_candidates(empty_grid)
    del domains[(4, 4)]
    changed, ok = forward_check(domains, (4, 4), 5)
    assert ok
    assert len(changed) == 20
    assert 5 not in domains[(4, 0)]
    assert 5 in domains[(0, 0)]  # Not a peer


def test_domain_wipeout_is_detected():
    domains = {(0, 1): {5}, (8, 8): {5}}
    changed, ok = forward_check(domains, (0, 0), 5)
    assert not ok
    assert changed == [(0, 1)]


@pytest.mark.parametrize("number", range(1, 10))
def test_restore_undoes_forward_check(puzzle, number):
    domains = get_all_candidates(puzzle)
    before = copy.deepcopy(domains)
    changed, _ = forward_check(domains, (0, 2), number)
    restore_domains(domains, changed, number)
    assert domains == before


@pytest.mark.parametrize("name", ["puzzle", "unsolvable_puzzle", "hard_puzzle"])
def test_same_decisions_as_mrv_with_no_more_nodes(request, name):
    """Both choose cells and numbers in the same order.

    So they must undo the same number of moves. Forward Checking only avoids
    entering states that are already dead ends.
    """
    grid = request.getfixturevalue(name)
    fc = forward_checking.solve(grid)
    mrv = mrv_solver.solve(grid)
    assert fc.status is mrv.status
    assert fc.solution == mrv.solution
    assert fc.metrics.backtracks == mrv.metrics.backtracks
    assert fc.metrics.nodes <= mrv.metrics.nodes
